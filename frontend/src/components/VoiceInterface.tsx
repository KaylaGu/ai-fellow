import React, { useState, useRef, useEffect } from 'react';
import './VoiceInterface.css';

interface VoiceInterfaceProps {
  isListening: boolean;
  onListeningChange: (listening: boolean) => void;
  onTranscript: (transcript: string) => void;
  apiBaseUrl: string;
}

const VoiceInterface: React.FC<VoiceInterfaceProps> = ({
  isListening,
  onListeningChange,
  onTranscript,
  apiBaseUrl
}) => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        setAudioBlob(audioBlob);
        await transcribeAudio(audioBlob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
      onListeningChange(true);
    } catch (error) {
      console.error('Error starting recording:', error);
      alert('Error accessing microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      onListeningChange(false);
    }
  };

  const transcribeAudio = async (audioBlob: Blob) => {
    try {
      const formData = new FormData();
      formData.append('file', audioBlob, 'recording.webm');

      const response = await fetch(`${apiBaseUrl}/api/voice/transcribe`, {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      if (data.transcript) {
        onTranscript(data.transcript);
      }
    } catch (error) {
      console.error('Error transcribing audio:', error);
      alert('Error transcribing audio. Please try again.');
    }
  };

  const handleToggleRecording = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  return (
    <div className="voice-interface">
      <button
        className={`voice-button ${isRecording ? 'recording' : ''}`}
        onClick={handleToggleRecording}
        disabled={!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia}
      >
        <span className="mic-icon">
          {isRecording ? '⏹' : '🎤'}
        </span>
        <span className="voice-button-text">
          {isRecording ? 'Stop Recording' : 'Start Voice Input'}
        </span>
      </button>
      {isRecording && (
        <div className="recording-indicator">
          <span className="pulse"></span>
          Recording...
        </div>
      )}
    </div>
  );
};

export default VoiceInterface;


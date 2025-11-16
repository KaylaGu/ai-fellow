import React from 'react';
import './EmotionModeToggle.css';

interface EmotionModeToggleProps {
  isEmotionMode: boolean;
  onToggle: (enabled: boolean) => void;
}

const EmotionModeToggle: React.FC<EmotionModeToggleProps> = ({ isEmotionMode, onToggle }) => {
  return (
    <div className="emotion-mode-toggle">
      <h3>Conversation Mode</h3>
      <div className="toggle-container">
        <label className="toggle-label">
          <input
            type="checkbox"
            checked={isEmotionMode}
            onChange={(e) => onToggle(e.target.checked)}
            className="toggle-input"
          />
          <span className="toggle-slider"></span>
          <span className="toggle-text">
            {isEmotionMode ? 'Emotion Processing' : 'General Chat'}
          </span>
        </label>
      </div>
      <p className="mode-description">
        {isEmotionMode
          ? 'Focus on processing emotions and therapeutic conversation'
          : 'General conversation with style learning'}
      </p>
    </div>
  );
};

export default EmotionModeToggle;


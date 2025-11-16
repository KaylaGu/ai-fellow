import React from 'react';
import './StyleAnalysis.css';

interface StyleAnalysisProps {
  analysis: any;
}

const StyleAnalysis: React.FC<StyleAnalysisProps> = ({ analysis }) => {
  if (!analysis || !analysis.sample_count || analysis.sample_count === 0) {
    return (
      <div className="style-analysis">
        <h3>Writing Style</h3>
        <p className="no-data">No style data yet. Start chatting to build your style profile!</p>
      </div>
    );
  }

  return (
    <div className="style-analysis">
      <h3>Your Writing Style</h3>
      
      <div className="style-section">
        <h4>Tone</h4>
        <div className="style-value">{analysis.tone || 'neutral'}</div>
      </div>

      <div className="style-section">
        <h4>Average Sentence Length</h4>
        <div className="style-value">{analysis.sentence_length?.toFixed(1) || 'N/A'} words</div>
      </div>

      {analysis.common_phrases && analysis.common_phrases.length > 0 && (
        <div className="style-section">
          <h4>Common Phrases</h4>
          <div className="phrases-list">
            {analysis.common_phrases.slice(0, 5).map((phrase: string, idx: number) => (
              <span key={idx} className="phrase-tag">{phrase}</span>
            ))}
          </div>
        </div>
      )}

      {analysis.vocabulary && Object.keys(analysis.vocabulary).length > 0 && (
        <div className="style-section">
          <h4>Frequent Words</h4>
          <div className="vocabulary-list">
            {Object.entries(analysis.vocabulary)
              .slice(0, 8)
              .map(([word, count]: [string, any]) => (
                <span key={word} className="word-tag">
                  {word} ({count})
                </span>
              ))}
          </div>
        </div>
      )}

      <div className="style-footer">
        <small>Based on {analysis.sample_count} samples</small>
      </div>
    </div>
  );
};

export default StyleAnalysis;


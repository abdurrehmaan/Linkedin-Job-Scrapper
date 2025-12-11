import React from 'react';

interface LoadingSpinnerProps {
  progress?: number;
  message?: string;
  estimatedTime?: number;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ 
  progress = 0, 
  message = 'Loading...',
  estimatedTime = 0
}) => {
  const getEstimatedTimeMessage = () => {
    if (estimatedTime > 60) {
      return `This may take up to ${Math.ceil(estimatedTime / 60)} minutes...`;
    } else if (estimatedTime > 30) {
      return 'This may take 30-60 seconds...';
    } else if (estimatedTime > 10) {
      return 'This may take 10-30 seconds...';
    }
    return '';
  };

  return (
    <div className="flex flex-col items-center justify-center space-y-6 p-8">
      <div className="relative">
        <div className="w-20 h-20 border-4 border-gray-200 rounded-full animate-spin border-t-green-500"></div>
        {progress > 0 && (
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-sm font-bold text-green-600">{progress}%</span>
          </div>
        )}
      </div>
      
      <div className="text-center space-y-2">
        <p className="text-gray-800 font-semibold text-lg">{message}</p>
        
        {progress > 0 && (
          <div className="w-64 bg-gray-200 rounded-full h-3 overflow-hidden">
            <div 
              className="bg-gradient-to-r from-green-500 to-green-600 h-3 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
        )}
        
        {estimatedTime > 10 && (
          <p className="text-sm text-gray-600 max-w-md font-medium">
            {getEstimatedTimeMessage()}
          </p>
        )}
        
        <div className="text-xs text-gray-600 space-y-1 max-w-md">
          <p>🔍 Scanning LinkedIn for the latest job postings</p>
          <p>📊 Processing and filtering results</p>
          {progress > 50 && <p>✨ Almost ready...</p>}
        </div>
      </div>
    </div>
  );
};
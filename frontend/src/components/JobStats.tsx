import React from 'react';

interface JobStatsProps {
  totalJobs: number;
  searchKeywords?: string;
  searchLocation?: string;
  message?: string;
  fallbackUsed?: boolean;
}

export const JobStats: React.FC<JobStatsProps> = ({ 
  totalJobs, 
  searchKeywords, 
  searchLocation,
  message,
  fallbackUsed = false
}) => {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center space-y-2 sm:space-y-0">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">
            {totalJobs > 0 ? `${totalJobs.toLocaleString()} Jobs Found` : 'No Jobs Found'}
          </h2>
          {searchKeywords && searchLocation && (
            <p className="text-gray-700 font-medium">
              for "{searchKeywords}" in {searchLocation}
            </p>
          )}
          {message && (
            <p className="text-sm text-gray-600 mt-1">{message}</p>
          )}
          {fallbackUsed && (
            <p className="text-sm text-orange-700 mt-1 font-medium">
              ⚠️ Fallback search was used due to limited results
            </p>
          )}
        </div>
        
        {totalJobs > 0 && (
          <div className="flex items-center space-x-4 text-sm text-gray-500">
            <div className="flex items-center space-x-1">
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
              </svg>
              <span>Latest LinkedIn Jobs</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
import React, { useState } from 'react';
import { JobSearchParams } from '@/types/job';

interface SearchFormProps {
  onSearch: (params: JobSearchParams) => void;
  isLoading: boolean;
}

export const SearchForm: React.FC<SearchFormProps> = ({ onSearch, isLoading }) => {
  const [keywords, setKeywords] = useState('');
  const [location, setLocation] = useState('');
  const [timePeriod, setTimePeriod] = useState(3600);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (keywords.trim() && location.trim()) {
      onSearch({
        keywords: keywords.trim(),
        location: location.trim(),
        time_period: timePeriod,
      });
    }
  };

  const timePeriodOptions = [
    { value: 3600, label: 'Past hour' },
    { value: 86400, label: 'Past 24 hours' },
    { value: 604800, label: 'Past week' },
    { value: 2592000, label: 'Past month' },
  ];

  const popularSearches = [
    { keywords: 'Full Stack Developer', location: 'Pakistan' },
    { keywords: 'MERN Stack', location: 'United Kingdom' },
    { keywords: 'React Developer', location: 'United States' },
    { keywords: 'Node.js Developer', location: 'Canada' },
  ];

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {/* Keywords Input */}
          <div className="space-y-2">
            <label htmlFor="keywords" className="block text-sm font-semibold text-gray-800">
              Job Keywords
            </label>
            <input
              type="text"
              id="keywords"
              value={keywords}
              onChange={(e) => setKeywords(e.target.value)}
              placeholder="Full Stack Developer, MERN Stack..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all placeholder-gray-500 text-gray-900"
              required
              disabled={isLoading}
            />
          </div>

          {/* Location Input */}
          <div className="space-y-2">
            <label htmlFor="location" className="block text-sm font-semibold text-gray-800">
              Location
            </label>
            <input
              type="text"
              id="location"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Pakistan, United Kingdom, USA..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all placeholder-gray-500 text-gray-900"
              required
              disabled={isLoading}
            />
          </div>

          {/* Time Period Select */}
          <div className="space-y-2">
            <label htmlFor="timePeriod" className="block text-sm font-semibold text-gray-800">
              Posted Within
            </label>
            <select
              id="timePeriod"
              value={timePeriod}
              onChange={(e) => setTimePeriod(Number(e.target.value))}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent outline-none transition-all text-gray-900"
              disabled={isLoading}
            >
              {timePeriodOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Search Button */}
        <div className="flex justify-center">
          <button
            type="submit"
            disabled={isLoading || !keywords.trim() || !location.trim()}
            className="bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white px-8 py-3 rounded-lg font-medium text-lg transition-colors duration-200 flex items-center space-x-2 min-w-[200px] justify-center"
          >
            {isLoading ? (
              <>
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Searching...
              </>
            ) : (
              <>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <span>SEARCH JOBS</span>
              </>
            )}
          </button>
        </div>

        {/* Popular Searches */}
        {!isLoading && (
          <div className="border-t pt-4">
            <p className="text-sm font-semibold text-gray-800 mb-3">Popular Searches:</p>
            <div className="flex flex-wrap gap-2">
              {popularSearches.map((search, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => {
                    setKeywords(search.keywords);
                    setLocation(search.location);
                  }}
                  className="text-sm px-4 py-2 bg-gray-100 hover:bg-green-100 text-gray-800 hover:text-green-700 rounded-full transition-colors border border-gray-200 hover:border-green-300"
                >
                  {search.keywords} in {search.location}
                </button>
              ))}
            </div>
          </div>
        )}
      </form>
    </div>
  );
};
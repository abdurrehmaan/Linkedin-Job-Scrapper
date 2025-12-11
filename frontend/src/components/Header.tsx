import React from 'react';

export const Header: React.FC = () => {
  return (
    <header className="bg-gradient-to-r from-green-600 to-green-700 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between py-6">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 bg-white rounded-xl flex items-center justify-center shadow-md">
                <span className="text-green-600 font-bold text-2xl">N</span>
              </div>
              <div>
                <h1 className="text-3xl font-bold text-white">Nokz Portal</h1>
                <p className="text-green-100 text-sm font-medium">Find Your Dream Job</p>
              </div>
            </div>
          </div>
          <nav className="hidden md:flex items-center space-x-8">
            <a href="#" className="text-white hover:text-green-200 transition-colors font-medium">Jobs</a>
            <a href="#" className="text-white hover:text-green-200 transition-colors font-medium">Companies</a>
            <a href="#" className="text-white hover:text-green-200 transition-colors font-medium">About</a>
            <a href="#" className="text-white hover:text-green-200 transition-colors font-medium">Contact</a>
          </nav>
        </div>
      </div>
    </header>
  );
};
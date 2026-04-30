import React, { useState, useRef, useEffect, useCallback } from "react";
import { Input } from "./ui/input";
import { cn } from "../lib/utils";
import { ChevronDown, Loader2, MapPin, Plane, X } from "lucide-react";
import { useDebounce } from "../hooks/useDebounce";
import { toast } from "sonner";

// Add a cache to store recent searches
interface CacheEntry {
  data: Airport[];
  timestamp: number;
}

const searchCache = new Map<string, CacheEntry>();
const CACHE_EXPIRY = 5 * 60 * 1000; // 5 minutes

interface Airport {
  code: string;
  name: string;
  city: string;
  country: string;
  fullName: string;
  matchType?: 'exact' | 'partial' | 'local'; // Added match type for highlighting
}

type Props = {
  label?: string;
  value: string;
  onChange: (val: string) => void;
  onAirportSelect?: (airport: { code: string; name: string }) => void;
  placeholder?: string;
  id?: string;
  disabled?: boolean;
  className?: string;
};

const AirportAutocomplete: React.FC<Props> = ({
  label,
  value,
  onChange,
  onAirportSelect,
  placeholder = "Search airports...",
  id,
  disabled,
  className,
}) => {
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [suggestions, setSuggestions] = useState<Airport[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [focusedSuggestion, setFocusedSuggestion] = useState(0);
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const debouncedSearchTerm = useDebounce(value, 300);



  // Fetch airport suggestions with caching and error handling
  useEffect(() => {
    const searchAirports = async (query: string) => {
      if (query.length < 1) {
        setSuggestions([]);
        return;
      }

      // Check cache first
      const cacheKey = query.toLowerCase();
      const cached = searchCache.get(cacheKey);
      
      if (cached && (Date.now() - cached.timestamp) < CACHE_EXPIRY) {
        setSuggestions(cached.data);
        return;
      }

      setIsLoading(true);
      setSuggestions([]);
      
      try {
        const response = await fetch(
          `/api/airports/autocomplete?query=${encodeURIComponent(query)}`,
          {
            headers: {
              'Accept': 'application/json',
              'Cache-Control': 'no-cache'
            }
          }
        );
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.success && Array.isArray(data.data)) {
          // Cache the results
          searchCache.set(cacheKey, {
            data: data.data,
            timestamp: Date.now()
          });
          
          setSuggestions(data.data);
        } else {
          throw new Error(data.error || 'Invalid response format');
        }
      } catch (error) {
        console.error('Error fetching airports:', error);
        toast.error('Failed to load airports. Using limited local data.', {
          description: 'The airport search might be limited.'
        });
        
        // Fallback to local matching if API fails
        const localResults = localAirports.filter(airport => 
          airport.code.toLowerCase().includes(query.toLowerCase()) ||
          airport.name.toLowerCase().includes(query.toLowerCase()) ||
          airport.city.toLowerCase().includes(query.toLowerCase())
        );
        setSuggestions(localResults);
      } finally {
        setIsLoading(false);
      }
    };

    // Debounce the search to avoid too many requests
    const timer = setTimeout(() => {
      searchAirports(debouncedSearchTerm);
    }, 300);
    
    return () => clearTimeout(timer);
  }, [debouncedSearchTerm]);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onChange(e.target.value);
    setShowSuggestions(true);
    setFocusedSuggestion(0);
  };

  const handleSuggestionClick = (airport: Airport) => {
    const displayValue = `${airport.name} (${airport.code})`;
    onChange(displayValue);
    if (onAirportSelect) {
      onAirportSelect({ code: airport.code, name: airport.name });
    }
    setShowSuggestions(false);
    
    // Move focus back to input after selection
    inputRef.current?.focus();
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setFocusedSuggestion(prev => 
        prev < suggestions.length - 1 ? prev + 1 : prev
      );
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setFocusedSuggestion(prev => (prev > 0 ? prev - 1 : 0));
    } else if (e.key === 'Enter' && suggestions.length > 0) {
      e.preventDefault();
      const airport = suggestions[focusedSuggestion];
      const displayValue = `${airport.name} (${airport.code})`;
      onChange(displayValue);
      if (onAirportSelect) {
        onAirportSelect({ code: airport.code, name: airport.name });
      }
      setShowSuggestions(false);
    } else if (e.key === 'Escape') {
      setShowSuggestions(false);
    }
  };

  // Close suggestions when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setShowSuggestions(false);
      }
    };

    if (showSuggestions) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [showSuggestions]);

  // Local fallback airports
  const localAirports: Airport[] = [
    {
      code: 'DEL',
      name: 'Indira Gandhi International Airport',
      city: 'New Delhi',
      country: 'India',
      fullName: 'Indira Gandhi International Airport (DEL)',
      matchType: 'local' as const
    },
    {
      code: 'BOM',
      name: 'Chhatrapati Shivaji Maharaj International Airport',
      city: 'Mumbai',
      country: 'India',
      fullName: 'Chhatrapati Shivaji Maharaj International Airport (BOM)',
      matchType: 'local' as const
    },
    {
      code: 'BLR',
      name: 'Kempegowda International Airport',
      city: 'Bangalore',
      country: 'India',
      fullName: 'Kempegowda International Airport (BLR)',
      matchType: 'local' as const
    },
    {
      code: 'MAA',
      name: 'Chennai International Airport',
      city: 'Chennai',
      country: 'India',
      fullName: 'Chennai International Airport (MAA)',
      matchType: 'local' as const
    },
    {
      code: 'CCU',
      name: 'Netaji Subhas Chandra Bose International Airport',
      city: 'Kolkata',
      country: 'India',
      fullName: 'Netaji Subhas Chandra Bose International Airport (CCU)',
      matchType: 'local' as const
    }
  ];

  // Highlight matching text in search results
  const highlightMatch = useCallback((text: string, query: string) => {
    if (!query || !text) return text;
    
    const parts = text.split(new RegExp(`(${query})`, 'gi'));
    return parts.map((part, i) => 
      part.toLowerCase() === query.toLowerCase() ? (
        <span key={i} className="font-bold text-blue-600 dark:text-blue-400">
          {part}
        </span>
      ) : (
        <span key={i}>{part}</span>
      )
    );
  }, []);

  return (
    <div className={cn("relative w-full", className)} ref={containerRef}>
      {label && (
        <label 
          htmlFor={id} 
          className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
        >
          {label}
        </label>
      )}
      <div className="relative">
        <Input
          id={id}
          ref={inputRef}
          type="text"
          value={value}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onFocus={() => setShowSuggestions(true)}
          placeholder={placeholder}
          disabled={disabled}
          className={cn(
            "w-full pr-10",
            isLoading && "pr-12"
          )}
          autoComplete="off"
          spellCheck="false"
          aria-autocomplete="list"
          aria-controls={showSuggestions ? `${id}-suggestions` : undefined}
          aria-expanded={showSuggestions}
          aria-haspopup="listbox"
          role="combobox"
        />
        <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center space-x-1">
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin text-gray-400" />
          ) : value ? (
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                onChange('');
                inputRef.current?.focus();
              }}
              className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 p-1 -mr-1"
              aria-label="Clear input"
            >
              <X className="h-4 w-4" />
            </button>
          ) : null}
          <ChevronDown
            className={cn(
              "h-4 w-4 text-gray-400 transition-transform",
              showSuggestions && "rotate-180"
            )}
            aria-hidden="true"
          />
        </div>
      </div>
      {showSuggestions && (
        <div
          id={`${id}-suggestions`}
          className="absolute z-50 mt-1 w-full rounded-md bg-white dark:bg-gray-800 shadow-lg ring-1 ring-black ring-opacity-5"
          role="listbox"
        >
          {isLoading ? (
            <div className="px-4 py-2 text-sm text-gray-500 dark:text-gray-400">
              <div className="flex items-center space-x-2">
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Searching airports...</span>
              </div>
            </div>
          ) : suggestions.length > 0 ? (
            <ul className="py-1 max-h-60 overflow-auto">
              {suggestions.map((airport, index) => (
                <li
                  key={`${airport.code}-${index}`}
                  id={`${id}-suggestion-${index}`}
                  role="option"
                  aria-selected={focusedSuggestion === index}
                  className={cn(
                    "px-4 py-2 cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700",
                    focusedSuggestion === index && "bg-gray-100 dark:bg-gray-700"
                  )}
                  onMouseDown={() => handleSuggestionClick(airport)}
                  onMouseEnter={() => setFocusedSuggestion(index)}
                >
                  <div className="flex items-center">
                    <div className="flex-shrink-0">
                      <Plane className="h-5 w-5 text-blue-500" />
                    </div>
                    <div className="ml-3 flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                          {highlightMatch(airport.name, value)}
                        </p>
                        <span className="ml-2 inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-100">
                          {airport.code}
                        </span>
                      </div>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                        {highlightMatch(airport.city, value)}, {highlightMatch(airport.country, value)}
                      </p>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <div className="px-4 py-2 text-sm text-gray-500 dark:text-gray-400">
              No airports found
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default AirportAutocomplete;

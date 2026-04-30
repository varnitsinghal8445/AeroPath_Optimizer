import { useEffect, useState } from 'react';
import { Alert, AlertDescription, AlertTitle } from './ui/alert';
import { AlertCircle, Clock, CloudRain, EyeOff, Plane, Snowflake, Sun, Wind, X } from 'lucide-react';
import { Button } from './ui/button';
import { cn } from '@/lib/utils';

interface FlightDelayAlertProps {
  flightNumber: string;
  origin: string;
  destination: string;
  date?: string;
  onDismiss: () => void;
}

export function FlightDelayAlert({ 
  flightNumber, 
  origin, 
  destination, 
  date,
  onDismiss 
}: FlightDelayAlertProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [delayPrediction, setDelayPrediction] = useState<{
    delay_risk: string;
    message: string;
    confidence: number;
    risk_factors?: string[];
    weather_condition: string;
    temperature: number;
    expected_delay?: string;
  } | null>(null);

  // Format date for display
  const formatDate = (dateStr: string) => {
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString('en-US', { 
        weekday: 'short', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch (e) {
      return dateStr;
    }
  };

  // Get weather icon based on condition
  const getWeatherIcon = (condition?: string) => {
    if (!condition) return <CloudRain className="h-4 w-4" />;
    
    const conditionLower = condition.toLowerCase();
    if (conditionLower.includes('thunder')) return <AlertCircle className="h-4 w-4" />;
    if (conditionLower.includes('rain') || conditionLower.includes('drizzle')) return <CloudRain className="h-4 w-4" />;
    if (conditionLower.includes('snow') || conditionLower.includes('sleet')) return <Snowflake className="h-4 w-4" />;
    if (conditionLower.includes('wind') || conditionLower.includes('breez')) return <Wind className="h-4 w-4" />;
    if (conditionLower.includes('fog') || conditionLower.includes('mist') || conditionLower.includes('haze')) return <EyeOff className="h-4 w-4" />;
    
    return <Sun className="h-4 w-4" />;
  };

  // Get alert variant based on delay risk
  const getAlertVariant = (delayRisk: string) => {
    switch (delayRisk?.toLowerCase()) {
      case 'high':
        return 'destructive';
      case 'moderate':
        return 'warning';
      default:
        return 'default';
    }
  };

  // Fetch delay prediction for the flight
  useEffect(() => {
    const fetchDelayPrediction = async () => {
      if (!date || !origin || !destination) {
        console.log('Missing required data:', { date, origin, destination });
        return;
      }
      
      try {
        setLoading(true);
        
        // Log the input date
        console.log('Flight delay check for:', {
          flightNumber,
          origin,
          destination,
          inputDate: date,
          parsedDate: new Date(date).toISOString(),
          currentTime: new Date().toISOString()
        });
        
        // For demo purposes, using fixed coordinates for the origin city
        const cityCoordinates: {[key: string]: {lat: number, lon: number}} = {
          'DEL': {lat: 28.5562, lon: 77.1000},  // Delhi
          'BOM': {lat: 19.0896, lon: 72.8656},  // Mumbai
          'BLR': {lat: 13.1986, lon: 77.7066},  // Bangalore
          'MAA': {lat: 12.9941, lon: 80.1709},  // Chennai
          'HYD': {lat: 17.2403, lon: 78.4294},  // Hyderabad
          'CCU': {lat: 22.6543, lon: 88.4467},  // Kolkata
          'GOI': {lat: 15.3800, lon: 73.8353},  // Goa
          'PNQ': {lat: 18.5822, lon: 73.9197},  // Pune
          'JAI': {lat: 26.8242, lon: 75.8122},  // Jaipur
          'AMD': {lat: 23.0715, lon: 72.6326},  // Ahmedabad
          'COK': {lat: 10.1526, lon: 76.4019},  // Kochi
          'CCJ': {lat: 11.1368, lon: 75.9553},  // Calicut
          'TRV': {lat: 8.4821, lon: 76.9201},   // Trivandrum
          'IXE': {lat: 12.9616, lon: 74.8901},  // Mangalore
          'IXB': {lat: 26.6849, lon: 88.3282}   // Bagdogra
        };
        // Get coordinates for origin city
      const originCoords = cityCoordinates[origin] || {lat: 28.5562, lon: 77.1000}; // Default to Delhi if not found
      
      const apiDate = new Date(date).toISOString().split('T')[0];
      const apiUrl = `/api/public/delay-prediction?origin_lat=${originCoords.lat}&origin_lon=${originCoords.lon}&date=${apiDate}`;
        
        console.log('Making API request to:', apiUrl);
        
        const response = await fetch(apiUrl);
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          console.error('API Error:', {
            status: response.status,
            statusText: response.statusText,
            error: errorData
          });
          throw new Error(errorData.error || 'Failed to fetch delay prediction');
        }
        
        const data = await response.json();
        
        if (data.success) {
          setDelayPrediction(data.prediction);
        } else {
          throw new Error(data.error || 'Failed to fetch delay prediction');
        }
      } catch (err) {
        console.error('Error fetching delay prediction:', err);
        // Don't show error to user for delay prediction failures
        // as it's a non-critical feature
      } finally {
        setLoading(false);
      }
    };

    fetchDelayPrediction();
  }, [flightNumber, origin, destination, date]);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-4">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border-l-4 border-red-400 p-4 mb-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="ml-3">
            <p className="text-sm text-red-700">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  if (!delayPrediction) {
    return null;
  }

  return (
    <Alert 
      className={cn(
        'relative overflow-visible mb-4',
        getAlertVariant(delayPrediction.delay_risk) === 'destructive' ? 'border-red-400' : '',
        getAlertVariant(delayPrediction.delay_risk) === 'warning' ? 'border-yellow-400' : ''
      )}
    >
      <div className="flex items-start">
        <div className="flex-shrink-0 mt-0.5">
          {getWeatherIcon(delayPrediction.weather_condition)}
        </div>
        <div className="ml-3 flex-1">
          <div className="flex justify-between items-start">
            <AlertTitle className="text-sm font-medium">
              Flight {flightNumber} - Delay Alert
            </AlertTitle>
            <button
              onClick={onDismiss}
              className="text-gray-400 hover:text-gray-500"
              aria-label="Dismiss"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <AlertDescription className="mt-1 text-sm text-gray-700">
            <div className="flex items-center">
              <Plane className="h-4 w-4 mr-1 text-gray-500" />
              <span className="font-medium">{origin}</span>
              <span className="mx-2">→</span>
              <span className="font-medium">{destination}</span>
            </div>
            {date && (
              <div className="mt-1 flex items-center text-xs text-gray-500">
                <Clock className="h-3 w-3 mr-1" />
                {formatDate(date)}
              </div>
            )}
            <div className="mt-2">
              <span className="font-medium">Delay Prediction:</span>{' '}
              <span className={cn(
                getAlertVariant(delayPrediction.delay_risk) === 'destructive' ? 'text-red-600' : '',
                getAlertVariant(delayPrediction.delay_risk) === 'warning' ? 'text-yellow-600' : ''
              )}>
                {delayPrediction.message}
              </span>
            </div>
            <div className="mt-2 text-sm">
              <div className="font-medium">Weather at {origin}:</div>
              <div className="flex items-center mt-1">
                {getWeatherIcon(delayPrediction.weather_condition)}
                <span className="ml-2">
                  {delayPrediction.weather_condition} • {Math.round(delayPrediction.temperature)}°C
                </span>
              </div>
            </div>
            {delayPrediction.risk_factors && delayPrediction.risk_factors.length > 0 && (
              <div className="mt-2 text-xs text-gray-500">
                <span className="font-medium">Risk Factors:</span> {delayPrediction.risk_factors.join(', ')}
              </div>
            )}
            <div className="mt-2 text-xs text-gray-400">
              <span className="font-medium">Confidence:</span> {delayPrediction.confidence}%
            </div>
          </AlertDescription>
        </div>
      </div>
    </Alert>
  );
}

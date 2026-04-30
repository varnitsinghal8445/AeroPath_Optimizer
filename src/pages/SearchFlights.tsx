import { useState, useCallback } from "react";
import { Button } from "../components/ui/button";
import { Label } from "../components/ui/label";
import { RadioGroup, RadioGroupItem } from "../components/ui/radio-group";
import { CalendarIcon, Search, RefreshCw, ArrowUpDown, Loader2 } from "lucide-react";
import { format } from "date-fns";
import { cn } from "../lib/utils";
import { Popover, PopoverTrigger, PopoverContent } from "../components/ui/popover";
import { Calendar } from "../components/ui/calendar";
import { toast } from "../components/ui/use-toast";
import { useToast } from "../components/ui/use-toast";
import FlightResultsTable, { Flight } from "../components/FlightResultsTable";
import { useMyBookings } from "../hooks/useMyBookings";
import AirportAutocomplete from "../components/AirportAutocomplete";
import { Alert, AlertDescription } from "../components/ui/alert";
import { AlertCircle } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { api } from "@/lib/api";

const preferences = [
  { label: "Cheapest", value: "cheapest" },
  { label: "Fastest", value: "fastest" },
  { label: "Optimal", value: "optimal" }
];

interface AirportData {
  code: string;
  name: string;
}

const BACKEND_URL = "/api"; // Using proxy in vite.config.ts

function applyFlightPreference(flights: Flight[], pref: string) {
  switch (pref) {
    case "cheapest":
      return [...flights].sort((a, b) => a.price - b.price);
    case "fastest":
      return [...flights].sort((a, b) => a.durationMins - b.durationMins);
    case "optimal":
      return [...flights].sort((a, b) => (
        (a.price / 100 + a.durationMins / 60 * 0.7) - (b.price / 100 + b.durationMins / 60 * 0.7)
      ));
    default:
      return flights;
  }
}

const SearchFlights = () => {
  const { addBooking } = useMyBookings();
  const { toast } = useToast();
  const [source, setSource] = useState("");
  const [destination, setDestination] = useState("");
  const [sourceAirport, setSourceAirport] = useState<AirportData | null>(null);
  const [destinationAirport, setDestinationAirport] = useState<AirportData | null>(null);
  const [date, setDate] = useState<Date>();
  const [preference, setPreference] = useState(preferences[0].value);
  const [isLoading, setIsLoading] = useState(false);
  const [isBooking, setIsBooking] = useState(false);
  const [flights, setFlights] = useState<Flight[]>([]);
  const USD_TO_INR_RATE = 83.5; // Current exchange rate
  const [selectedFlight, setSelectedFlight] = useState<Flight | null>(null);
  const [bookingReference, setBookingReference] = useState<string | null>(null);
  const [delayPrediction, setDelayPrediction] = useState<any>(null);
  const [bookingFlightId, setBookingFlightId] = useState<string | null>(null);
  const [showResults, setShowResults] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleSearch();
  };

  const validateInputs = () => {
    if (!sourceAirport?.code || !destinationAirport?.code || !date) {
      toast({
        title: "Missing Information",
        description: "Please select source, destination, and departure date",
        variant: "destructive",
      });
      return false;
    }

    if (sourceAirport.code === destinationAirport.code) {
      toast({
        title: "Invalid Selection",
        description: "Source and destination airports cannot be the same",
        variant: "destructive",
      });
      return false;
    }

    const today = new Date();
    today.setHours(0, 0, 0, 0);
    
    if (date < today) {
      toast({
        title: "Invalid Date",
        description: "Please select a future date for departure",
        variant: "destructive",
      });
      return false;
    }

    return true;
  };

  const handleSearch = useCallback(async () => {
    if (!validateInputs()) return;

    setIsLoading(true);
    setShowResults(false);

    try {
      const departureDate = format(date, 'yyyy-MM-dd');
      const result = await api<{ success: boolean; data: { data: any[] }; error?: string }>(
        `/flights/search?${new URLSearchParams({
          origin: sourceAirport.code,
          destination: destinationAirport.code,
          departureDate,
          travelClass: 'ECONOMY',
          directOnly: 'false'
        })}`
      );
      
      if (!result.success) {
        throw new Error(result.error || "Failed to fetch flights");
      }

      // Transform Amadeus API response to match our Flight type
      const formattedFlights = result.data.data.map((flight: any) => {
        const durationMatch = flight.itineraries[0].duration.match(/PT(\d+H)?(\d+M)?/);
        let durationMins = 0;
        if (durationMatch) {
          const hours = parseInt(durationMatch[1]) || 0;
          const minutes = parseInt(durationMatch[2]) || 0;
          durationMins = hours * 60 + minutes;
        }

        return {
          id: flight.id,
          airline: flight.itineraries[0].segments[0].carrierCode,
          flightNumber: flight.itineraries[0].segments[0].number,
          depart: flight.itineraries[0].segments[0].departure.iataCode,
          arrive: flight.itineraries[0].segments.slice(-1)[0].arrival.iataCode,
          departureTime: new Date(flight.itineraries[0].segments[0].departure.at).toISOString(),
          arrivalTime: new Date(flight.itineraries[0].segments.slice(-1)[0].arrival.at).toISOString(),
          durationMins,
          // The price from the API is already in INR
          price: Math.round(parseFloat(flight.price.total)),
          currency: 'INR',
          originalPrice: parseFloat(flight.price.total), // Store original price for reference
          stops: flight.itineraries[0].segments.length - 1
        };
      });

      if (formattedFlights.length === 0) {
        setFlights([]);
        setShowResults(true);
        toast({
          title: "No flights found",
          description: "No flight results for the selected route/date.",
        });
        setIsLoading(false);
        return;
      }

      setFlights(applyFlightPreference(formattedFlights, preference));
      setShowResults(true);
    } catch (err: any) {
      setFlights([]);
      setShowResults(true);
      toast({
        title: "Error",
        description: err.message || "There was an error getting flight data. Please try again.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  }, [sourceAirport, destinationAirport, date, preference]);

  const handleBookFlight = useCallback(async (flight: Flight) => {
    if (!sourceAirport || !destinationAirport || !date) {
      toast({
        title: "Missing Information",
        description: "Please select source, destination, and departure date",
        variant: "destructive",
      });
      return;
    }
    
    // Prevent multiple clicks
    if (isBooking) return;
    
    try {
      setIsBooking(true);
      setBookingFlightId(flight.id);
      
      const bookingPayload = {
        flight_number: flight.flightNumber,
        departure_airport: sourceAirport.code,
        arrival_airport: destinationAirport.code,
        departure_time: flight.departureTime,
        arrival_time: flight.arrivalTime,
        airline: flight.airline,
        price: flight.price,
        booking_date: new Date().toISOString()
      };
      
      console.log('Sending booking payload:', bookingPayload);
      
      // 1. Book the flight
      const bookingResponse = await api<{ booking_reference: string, message: string }>('/bookings', {
        method: 'POST',
        body: JSON.stringify(bookingPayload)
      });
      
      if (!bookingResponse.booking_reference) {
        throw new Error('No booking reference received from server');
      }
      
      // 2. Get delay prediction
      let delayPrediction = null;
      try {
        const predictionResponse = await api<{ prediction: any, booking: any }>(
          `/api/flights/delay-prediction?booking_reference=${bookingResponse.booking_reference}`
        );
        delayPrediction = predictionResponse.prediction;
      } catch (error) {
        console.warn('Could not get delay prediction:', error);
        delayPrediction = {
          delay_risk: 'unknown',
          message: 'Delay information not available',
          expected_delay: 'Unknown'
        };
      }
      
      // 3. Update local state
      setBookingReference(bookingResponse.booking_reference);
      setDelayPrediction(delayPrediction);
      setSelectedFlight(flight);
      
      // 4. Show success toast with delay information
      toast({
        title: "Flight Booked!",
        description: `Your flight has been booked successfully. Booking reference: ${bookingResponse.booking_reference}`,
      });
      
      // 5. Navigate to My Bookings page after a short delay
      setTimeout(() => {
        navigate('/my-bookings');
      }, 1000);
      
    } catch (error) {
      console.error('Booking error:', error);
      toast({
        title: "Booking Failed",
        description: error instanceof Error ? error.message : "Failed to book flight. Please try again.",
        variant: "destructive",
      });
    } finally {
      setIsBooking(false);
      setBookingFlightId(null);
    }
  }, [sourceAirport, destinationAirport, date, addBooking, navigate]);



  const swapLocations = () => {
    if (!sourceAirport || !destinationAirport) return;
    
    const tempAirport = sourceAirport;
    const tempInput = source;
    
    setSourceAirport(destinationAirport);
    setDestinationAirport(tempAirport);
    setSource(destination);
    setDestination(tempInput);
  };

  const resetForm = () => {
    setSource("");
    setDestination("");
    setSourceAirport(null);
    setDestinationAirport(null);
    setDate(undefined);
    setFlights([]);
    setShowResults(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-100 to-slate-100 dark:from-blue-950 dark:to-slate-900 py-12">
      <div className="w-full max-w-6xl flex flex-col items-center px-4">
        <form
          className="bg-background rounded-xl shadow-2xl px-8 py-10 max-w-md w-full flex flex-col gap-6 animate-fade-in"
          onSubmit={handleSubmit}
          autoComplete="off"
        >
          <div className="space-y-4">
            <div className="space-y-4">
              <div className="relative">
                <div className="space-y-2">
                  <Label htmlFor="source">From</Label>
                  <AirportAutocomplete
                    id="source"
                    value={source}
                    onChange={setSource}
                    onAirportSelect={(airport) => {
                      setSourceAirport(airport);
                      setSource(`${airport.name} (${airport.code})`);
                    }}
                    placeholder="City or Airport"
                  />
                </div>
                
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  className="absolute right-4 top-1/2 -translate-y-1/2 h-8 w-8 rounded-full"
                  onClick={swapLocations}
                  disabled={!sourceAirport || !destinationAirport}
                >
                  <ArrowUpDown className="h-4 w-4" />
                </Button>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="destination">To</Label>
                <AirportAutocomplete
                  id="destination"
                  value={destination}
                  onChange={setDestination}
                  onAirportSelect={(airport) => {
                    setDestinationAirport(airport);
                    setDestination(`${airport.name} (${airport.code})`);
                  }}
                  placeholder="City or Airport"
                />
              </div>
              
              <div className="space-y-2">
                <Label>Departure Date</Label>
                <Popover>
                  <PopoverTrigger asChild>
                    <Button
                      variant={"outline"}
                      className={cn(
                        "w-full justify-start pl-3 text-left font-normal",
                        !date && "text-muted-foreground"
                      )}
                      type="button"
                      disabled={isLoading}
                    >
                      <CalendarIcon className="mr-2 h-4 w-4" />
                      {date ? format(date, "PPP") : <span>Select date</span>}
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-auto p-0" align="start">
                    <Calendar
                      mode="single"
                      selected={date}
                      onSelect={setDate}
                      initialFocus
                      className="p-3"
                      disabled={(date) =>
                        date < new Date(new Date().toDateString()) // disable past dates
                      }
                    />
                  </PopoverContent>
                </Popover>
              </div>
            </div>
            
            <div className="space-y-6 pt-2">
              <div>
                <Label className="mb-2 block">Travel Date</Label>
                <Popover>
                  <PopoverTrigger asChild>
                    <Button
                      variant={"outline"}
                      className={cn(
                        "w-full justify-start pl-3 text-left font-normal",
                        !date && "text-muted-foreground"
                      )}
                      type="button"
                      disabled={isLoading}
                    >
                      <CalendarIcon className="mr-2 h-4 w-4" />
                      {date ? format(date, "PPP") : <span>Select date</span>}
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-auto p-0" align="start">
                    <Calendar
                      mode="single"
                      selected={date}
                      onSelect={setDate}
                      initialFocus
                      className="p-3"
                      disabled={(date) =>
                        date < new Date(new Date().toDateString()) // disable past dates
                      }
                    />
                  </PopoverContent>
                </Popover>
              </div>
              
              <div>
                <Label className="mb-2 block">Sort By</Label>
                <RadioGroup
                  value={preference}
                  onValueChange={setPreference}
                  className="grid grid-cols-3 gap-2"
                >
                  {preferences.map((option) => (
                    <div key={option.value} className="flex items-center space-x-2">
                      <RadioGroupItem value={option.value} id={option.value} />
                      <Label htmlFor={option.value} className="text-sm font-normal">
                        {option.label}
                      </Label>
                    </div>
                  ))}
                </RadioGroup>
              </div>
              
              <div className="flex gap-3 pt-2">
                <Button
                  type="button"
                  variant="outline"
                  className="flex-1"
                  onClick={resetForm}
                  disabled={isLoading}
                >
                  <RefreshCw className="mr-2 h-4 w-4" />
                  Reset
                </Button>
                <Button
                  type="submit"
                  className="flex-1"
                  size="lg"
                  disabled={isLoading}
                >
                  {isLoading ? (
                    <>
                      <Search className="mr-2 h-4 w-4 animate-spin" />
                      Searching...
                    </>
                  ) : (
                    <>
                      <Search className="mr-2 h-4 w-4" />
                      Search Flights
                    </>
                  )}
                </Button>
              </div>
            </div>
          </div>
        </form>
        {showResults && (
          <div className="w-full mt-8">
            <div className="border rounded-lg overflow-hidden">
              <FlightResultsTable 
                flights={flights.slice(0, 15)} 
                onBook={handleBookFlight}
                bookingFlightId={bookingFlightId}
                showBookingDate={false}
              />
            </div>
          </div>
        )}
        {selectedFlight && bookingReference && (
          <div className="mt-8 space-y-4">
            <Alert className={cn(
              delayPrediction?.delay_risk === 'high' ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800' :
              delayPrediction?.delay_risk === 'moderate' ? 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800' :
              'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
            )}>
              <div className="flex items-start gap-3">
                <AlertCircle className={cn(
                  'h-5 w-5 mt-0.5',
                  delayPrediction?.delay_risk === 'high' ? 'text-red-600 dark:text-red-400' :
                  delayPrediction?.delay_risk === 'moderate' ? 'text-yellow-600 dark:text-yellow-400' :
                  'text-green-600 dark:text-green-400'
                )} />
                <div>
                  <h3 className="font-medium">
                    Flight {selectedFlight.flightNumber} Booked! {bookingReference && `(Ref: ${bookingReference})`}
                  </h3>
                  <AlertDescription className="mt-1">
                    {delayPrediction ? (
                      <>
                        <p>{delayPrediction.message}</p>
                        {delayPrediction.confidence > 0 && (
                          <div className="mt-2">
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div 
                                className={cn(
                                  'h-2 rounded-full',
                                  delayPrediction.delay_risk === 'high' ? 'bg-red-500' :
                                  delayPrediction.delay_risk === 'moderate' ? 'bg-yellow-500' :
                                  'bg-green-500'
                                )}
                                style={{ width: `${delayPrediction.confidence}%` }}
                              />
                            </div>
                            <p className="text-xs text-muted-foreground mt-1">
                              Confidence: {delayPrediction.confidence}%
                            </p>
                          </div>
                        )}
                      </>
                    ) : (
                      <p>Checking for potential delays...</p>
                    )}
                  </AlertDescription>
                </div>
              </div>
            </Alert>
          </div>
        )}
      </div>
    </div>
  );
};

export default SearchFlights;

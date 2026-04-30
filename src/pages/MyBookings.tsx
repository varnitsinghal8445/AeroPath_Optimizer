import { useMyBookings } from "@/hooks/useMyBookings";
import FlightResultsTable, { Flight } from "@/components/FlightResultsTable";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { FlightDelayAlert } from "@/components/FlightDelayAlert";
import { Loader2 } from "lucide-react";

interface FlightWithPrediction extends Flight {
  showDelayAlert?: boolean;
}

export default function MyBookings() {
  const { bookings, isLoading, error, refreshBookings } = useMyBookings();
  const [flightsWithPredictions, setFlightsWithPredictions] = useState<FlightWithPrediction[]>([]);
  const [showDelayAlerts, setShowDelayAlerts] = useState<Record<string, boolean>>({});
  const navigate = useNavigate();

  // Show delay alerts for all flights
  useEffect(() => {
    const updatedFlights = bookings.map(flight => ({
      ...flight,
      showDelayAlert: !showDelayAlerts[flight.id]
    }));
    
    setFlightsWithPredictions(updatedFlights);
  }, [bookings]);

  // Toggle delay alert for a specific flight
  const toggleDelayAlert = (flightId: string, show: boolean) => {
    setShowDelayAlerts(prev => ({
      ...prev,
      [flightId]: show
    }));
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
        <p className="mt-4 text-muted-foreground">Loading your bookings...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh]">
        <p className="text-destructive mb-4">{error}</p>
        <Button onClick={refreshBookings}>Try Again</Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-start min-h-[60vh] pt-12">
      <div className="flex items-center justify-between w-full max-w-4xl mb-4 px-2">
        <h2 className="text-2xl font-bold">My Bookings</h2>
        <div className="flex gap-2">
          <Button variant="outline" onClick={refreshBookings}>
            Refresh
          </Button>
          <Button variant="outline" onClick={() => navigate("/search-flights")}>
            Back to Search
          </Button>
        </div>
      </div>
      


      {/* Show delay alerts for flights */}
      <div className="w-full max-w-4xl space-y-4 mb-6">
        {flightsWithPredictions
          .filter(flight => flight.showDelayAlert && !showDelayAlerts[flight.id])
          .map(flight => (
            <div key={`alert-${flight.id}`} className="w-full mb-4">
              <FlightDelayAlert 
                flightNumber={flight.flightNumber} 
                origin={flight.depart} 
                destination={flight.arrive}
                date={flight.departureTime || flight.arrivalTime || flight.date || new Date().toISOString()}
                onDismiss={() => toggleDelayAlert(flight.id, true)}
              />
            </div>
          ))}
      </div>

      {!bookings.length ? (
        <div className="text-muted-foreground text-center mt-8">
          <p className="mb-2">You have no bookings yet.</p>
          <p className="text-sm text-muted-foreground">Bookings you make will appear here.</p>
          <Button 
            variant="outline" 
            className="mt-4"
            onClick={() => navigate("/search-flights")}
          >
            Search Flights
          </Button>
        </div>
      ) : (
        <div className="w-full max-w-4xl">
          <FlightResultsTable 
            flights={flightsWithPredictions} 
            showActions={false}
            showBookingDate={true}
          />
        </div>
      )}
    </div>
  );
}

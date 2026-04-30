import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Button } from "@/components/ui/button";

export interface Flight {
  id: string;
  airline: string;
  flightNumber: string;
  depart: string;
  arrive: string;
  departureTime: string;
  arrivalTime: string;
  durationMins: number;
  price: number;
  // Added for booking functionality
  bookingReference?: string;
  source?: string;
  destination?: string;
  date?: string;
  bookingDate?: string; // Date when the booking was made
  status?: string;
  showDelayAlert?: boolean;
  delayPrediction?: {
    delay_risk: string;
    message: string;
    confidence: number;
    weather_condition?: string;
    temperature?: number;
  };
}

interface Props {
  flights: Flight[];
  onBook?: (flight: Flight) => void;
  bookingFlightId?: string | null;
  showActions?: boolean;
  showBookingDate?: boolean;
}

export default function FlightResultsTable({ 
  flights, 
  onBook, 
  bookingFlightId,
  showActions = true,
  showBookingDate = false
}: Props) {
  if (!flights.length) {
    return <div className="text-center text-muted-foreground py-8">No flights found.</div>;
  }
  // Format date for display
  const formatDate = (dateString: string) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="mt-8 w-full">
      <Table className="w-full table-auto">
        <TableHeader>
          <TableRow className="whitespace-nowrap">
            <TableHead className="min-w-[140px]">Airline</TableHead>
            <TableHead className="min-w-[80px]">Flight #</TableHead>
            <TableHead className="min-w-[100px] text-center">Departs</TableHead>
            <TableHead className="min-w-[100px] text-center">Arrives</TableHead>
            <TableHead className="min-w-[80px]">Duration</TableHead>
            <TableHead className="min-w-[100px] text-right">Price (₹)</TableHead>
            {showBookingDate && <TableHead className="min-w-[180px]">Booked On</TableHead>}
            {showActions && <TableHead className="min-w-[120px]"></TableHead>}
          </TableRow>
        </TableHeader>
        <TableBody>
          {flights.map(flight => (
            <TableRow key={flight.id}>
              <TableCell className="font-medium">
                <div className="flex items-center gap-2">
                  <span className="text-muted-foreground">{flight.airline}</span>
                </div>
              </TableCell>
              <TableCell className="font-mono font-medium">{flight.flightNumber}</TableCell>
              <TableCell className="text-center">
                <div className="flex flex-col items-center">
                  <div className="text-sm text-muted-foreground">
                    {flight.departureTime ? (
                      new Date(flight.departureTime).toLocaleDateString('en-US', { 
                        month: 'short', 
                        day: 'numeric' 
                      })
                    ) : 'N/A'}
                  </div>
                  <div className="font-medium">
                    {flight.departureTime ? (
                      new Date(flight.departureTime).toLocaleTimeString('en-US', { 
                        hour: '2-digit', 
                        minute: '2-digit', 
                        hour12: true 
                      })
                    ) : 'N/A'}
                  </div>
                  <div className="text-sm font-semibold">{flight.depart}</div>
                </div>
              </TableCell>
              <TableCell className="text-center">
                <div className="flex flex-col items-center">
                  <div className="text-sm text-muted-foreground">
                    {flight.arrivalTime ? (
                      new Date(flight.arrivalTime).toLocaleDateString('en-US', { 
                        month: 'short', 
                        day: 'numeric' 
                      })
                    ) : 'N/A'}
                  </div>
                  <div className="font-medium">
                    {flight.arrivalTime ? (
                      new Date(flight.arrivalTime).toLocaleTimeString('en-US', { 
                        hour: '2-digit', 
                        minute: '2-digit', 
                        hour12: true 
                      })
                    ) : 'N/A'}
                  </div>
                  <div className="text-sm font-semibold">{flight.arrive}</div>
                </div>
              </TableCell>
              <TableCell className="whitespace-nowrap">
                {Math.floor(flight.durationMins / 60)}h {flight.durationMins % 60}m
              </TableCell>
              <TableCell className="text-right font-semibold text-primary">
                ₹{flight.price.toLocaleString('en-IN')}
              </TableCell>
              {showBookingDate && (
                <TableCell>{flight.bookingDate ? formatDate(flight.bookingDate) : 'N/A'}</TableCell>
              )}
              {showActions && (
                <TableCell>
                  {onBook && (
                    <Button
                      size="sm"
                      className="px-3 py-1"
                      disabled={bookingFlightId === flight.id}
                      onClick={() => onBook(flight)}
                    >
                      {bookingFlightId === flight.id ? "Booking..." : "Book"}
                    </Button>
                  )}
                </TableCell>
              )}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

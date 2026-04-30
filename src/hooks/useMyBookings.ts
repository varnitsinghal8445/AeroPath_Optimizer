import { useCallback, useState, useEffect } from "react";
import { Flight } from "@/components/FlightResultsTable";
import { api } from "@/lib/api";

// Helper function to safely parse date
function safeDateParse(dateString: any): Date {
  try {
    if (!dateString) return new Date();
    const date = new Date(dateString);
    return isNaN(date.getTime()) ? new Date() : date;
  } catch (e) {
    console.warn('Date parse error, using current date:', e);
    return new Date();
  }
}

// Helper function to parse time string (HH:MM AM/PM) to hours and minutes
function parseTimeString(timeStr: string): { hours: number; minutes: number } {
  try {
    const [time, period] = timeStr.split(' ');
    let [hours, minutes] = time.split(':').map(Number);
    
    // Convert to 24-hour format
    if (period?.toLowerCase() === 'pm' && hours < 12) {
      hours += 12;
    } else if (period?.toLowerCase() === 'am' && hours === 12) {
      hours = 0;
    }
    
    return { hours, minutes };
  } catch (e) {
    console.warn('Error parsing time string, using current time:', timeStr, e);
    const now = new Date();
    return { hours: now.getHours(), minutes: now.getMinutes() };
  }
}

// Helper function to format time as HH:MM AM/PM
function formatTimeString(date: Date): string {
  return date.toLocaleTimeString([], { 
    hour: '2-digit', 
    minute: '2-digit',
    hour12: true 
  }).replace(/\s/g, ''); // Remove any spaces
}

// Helper function to transform booking data to Flight interface
function transformBookingToFlight(booking: any): Flight {
  try {
    // Handle both string dates and Date objects
    const safeDate = (date: any) => {
      if (!date) return new Date();
      return date instanceof Date ? date : new Date(date);
    };
    
    const departureDate = safeDate(booking.departure_time);
    const arrivalDate = safeDate(booking.arrival_time);
    
    // Format the times as strings in 12-hour format with AM/PM
    const formatTime = (date: Date) => {
      return date.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: true 
      });
    };
    
    const departureTime = formatTime(departureDate);
    const arrivalTime = formatTime(arrivalDate);
    
    // Calculate duration in minutes if not provided
    const durationMins = booking.duration_mins || 
      Math.round((arrivalDate.getTime() - departureDate.getTime()) / (1000 * 60));
    
    // Ensure we have valid date strings for display
    const formatDateString = (date: Date) => {
      return date.toISOString();
    };
    
    return {
      id: String(booking.id || booking.flight_id || ''),
      airline: booking.airline || 'Unknown Airline',
      flightNumber: booking.flight_number || '',
      depart: booking.departure_airport || '',
      arrive: booking.arrival_airport || '',
      departureTime: booking.departure_time ? formatDateString(safeDate(booking.departure_time)) : '',
      arrivalTime: booking.arrival_time ? formatDateString(safeDate(booking.arrival_time)) : '',
      durationMins: durationMins,
      price: parseFloat(booking.price) || 0,
      bookingReference: booking.booking_reference || '',
      bookingDate: booking.booking_date || booking.created_at || new Date().toISOString()
    };
  } catch (error) {
    console.error('Error transforming booking to flight:', error, booking);
    // Return a valid flight object with default values
    return {
      id: String(booking.id || ''),
      airline: booking.airline || 'Unknown Airline',
      flightNumber: booking.flight_number || '',
      depart: booking.departure_airport || '',
      arrive: booking.arrival_airport || '',
      departureTime: new Date().toISOString(),
      arrivalTime: new Date(Date.now() + 3600000).toISOString(), // 1 hour later
      durationMins: booking.duration_mins || 60,
      price: parseFloat(booking.price) || 0,
      bookingReference: booking.booking_reference || '',
      bookingDate: booking.booking_date || booking.created_at || new Date().toISOString()
    };
  }
};

/**
 * Hook to manage bookings array statefully.
 */
export function useMyBookings() {
  const [bookings, setBookings] = useState<Flight[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch bookings from the backend
  const fetchBookings = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      console.log('Fetching bookings...');
      const response = await api<any[]>('/bookings');
      
      // Ensure response is an array
      const bookingsData = Array.isArray(response) ? response : [];
      console.log(`Found ${bookingsData.length} bookings`);
      
      // Transform the data to match the Flight interface
      const transformedBookings = bookingsData.map(booking => {
        try {
          return transformBookingToFlight(booking);
        } catch (error) {
          console.warn('Error transforming booking:', booking, error);
          return null;
        }
      }).filter(Boolean) as Flight[]; // Filter out any null values
      
      console.log('Successfully transformed bookings:', transformedBookings);
      setBookings(transformedBookings);
      
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to fetch bookings';
      console.error('Error in fetchBookings:', errorMessage, err);
      setError(errorMessage);
      setBookings([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Fetch bookings on mount
  useEffect(() => {
    fetchBookings();
  }, [fetchBookings]);

  // Add a new booking
  const addBooking = useCallback(async (flight: Flight) => {
    try {
      // Use the flight's existing date and time strings directly
      // as they should already be in the correct format from the search results
      const bookingPayload = {
        flight_number: String(flight.flightNumber || ''),
        departure_airport: String(flight.depart || ''),
        arrival_airport: String(flight.arrive || ''),
        departure_time: flight.departureTime, // Use the pre-formatted time string
        arrival_time: flight.arrivalTime,     // Use the pre-formatted time string
        airline: String(flight.airline || 'Unknown Airline'),
        price: Math.max(0, parseFloat(String(flight.price)) || 0),
        duration_mins: flight.durationMins || 0
      };
      
      console.log('Booking payload:', bookingPayload);
      
      const response = await api('/bookings', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(bookingPayload)
      });

      console.log('Booking created successfully:', response);
      
      // Refresh the bookings list
      await fetchBookings();
      return response;
      
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to create booking';
      console.error('Error in addBooking:', errorMessage, err);
      setError(errorMessage);
      throw new Error(errorMessage);
    }
  }, [fetchBookings]);

  // Remove a booking
  const removeBooking = useCallback(async (bookingId: string) => {
    try {
      console.log('Deleting booking:', bookingId);
      await api(`/bookings/${bookingId}`, {
        method: 'DELETE'
      });

      // Refresh bookings after removing one
      await fetchBookings();
    } catch (err) {
      console.error('Error removing booking:', err);
      setError(err instanceof Error ? err.message : 'Failed to cancel booking');
      throw err;
    }
  }, [fetchBookings]);

  return { 
    bookings, 
    isLoading, 
    error, 
    addBooking, 
    removeBooking, 
    refreshBookings: fetchBookings 
  };
}

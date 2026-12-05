
import { useCallback, useEffect, useState } from "react";
import { CalendarDays, RefreshCw, XCircle } from "lucide-react";
import "./MyBookings.css";

const API_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

interface Appointment {
  appointment_id: number;
  customer_id: number;
  vehicle_id: number;
  centre_id: number;
  slot_id: number;
  service_category: string;
  issue_description: string;
  booking_status: string;
  created_at: string;
  vehicle_brand: string;
  vehicle_model: string;
  registration_number: string;
}

export default function MyBookings() {
  const [bookings, setBookings] = useState<Appointment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  
  const fetchBookings = useCallback(async () => {
    const customerId = localStorage.getItem("autocare_customer_id");
    await Promise.resolve();
    if (!customerId) {
      setError("Please register your vehicle first.");
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response = await fetch(
        `${API_URL}/api/appointments/customer/${customerId}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load bookings");
      }

      setBookings(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }, []);

  async function cancelBooking(id: number) {
    if (!window.confirm("Are you sure you want to cancel this booking?")) {
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/api/appointments/${id}/cancel`,
        { method: "PUT" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Cancellation failed");
      }

      await fetchBookings();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Cancellation failed");
    }
  }

 useEffect(() => {
  const timer = window.setTimeout(() => {
    void fetchBookings();
  }, 0);

  return () => window.clearTimeout(timer);
}, [fetchBookings]);

  return (
    <section className="bookings-section">
      <div className="bookings-heading">
        <div>
          <h2><CalendarDays size={22} /> My Bookings</h2>
          <p>Manage your vehicle service appointments</p>
        </div>

        <button onClick={fetchBookings} className="refresh-bookings">
          <RefreshCw size={17} /> Refresh
        </button>
      </div>

      {loading && <p>Loading your bookings...</p>}
      {error && <p className="booking-error">{error}</p>}

      {!loading && !error && bookings.length === 0 && (
        <p>No appointments found. Book a service to see it here.</p>
      )}

      <div className="booking-list">
        {bookings.map((booking) => (
          <article className="booking-card" key={booking.appointment_id}>
            <div className="booking-card-top">
              <h3>{booking.service_category}</h3>
              <span className={`booking-status ${booking.booking_status}`}>
                {booking.booking_status}
              </span>
            </div>

            <p>Booking ID: #{booking.appointment_id}</p>
            <p>Vehicle: {booking.vehicle_brand} {booking.vehicle_model}</p>
            <p>Registration: {booking.registration_number}</p>
            <p>Service Centre ID: {booking.centre_id}</p>
            <p>Slot ID: {booking.slot_id}</p>
            <p>Issue: {booking.issue_description}</p>
            <p>
              Created: {new Date(booking.created_at).toLocaleString()}
            </p>

            {booking.booking_status !== "cancelled" && (
              <button
                className="cancel-booking"
                onClick={() => cancelBooking(booking.appointment_id)}
              >
                <XCircle size={16} /> Cancel Booking
              </button>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}

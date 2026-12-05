
import { useState } from "react";
import "./CustomerRegistration.css";
const API_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export default function CustomerRegistration() {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [language, setLanguage] = useState("English");

  const [vehicleType, setVehicleType] = useState("Car");
  const [brand, setBrand] = useState("");
  const [model, setModel] = useState("");
  const [registration, setRegistration] = useState("");

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);
    setMessage("");

    try {
      // Register customer using query parameters
      const customerParams = new URLSearchParams({
        name,
        phone,
        preferred_language: language,
      });

      const customerResponse = await fetch(
        `${API_URL}/api/customers/?${customerParams.toString()}`,
        { method: "POST" }
      );

      const customerData = await customerResponse.json();

      if (!customerResponse.ok) {
        throw new Error(customerData.detail || "Customer registration failed");
      }

      // Register vehicle using JSON body
      const vehicleResponse = await fetch(`${API_URL}/api/vehicles/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          customer_id: customerData.customer_id,
          vehicle_type: vehicleType,
          brand,
          model,
          registration_number: registration,
        }),
      });

      const vehicleData = await vehicleResponse.json();

      if (!vehicleResponse.ok) {
        throw new Error(vehicleData.detail || "Vehicle registration failed");
      }
      localStorage.setItem(
        "autocare_customer_id",
        String(customerData.customer_id)
    );
      setMessage("Customer and vehicle registered successfully!");

      setName("");
      setPhone("");
      setBrand("");
      setModel("");
      setRegistration("");
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Something went wrong"
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="registration-section">
      <h2>Register Your Vehicle</h2>
      <p>Enter your details to get started with AutoCare AI.</p>

      <form onSubmit={handleSubmit}>
        <h3>Customer Details</h3>

        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Full Name"
          required
        />

        <input
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="Phone Number"
          type="tel"
          required
        />

        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
        >
          <option value="English">English</option>
          <option value="Hindi">Hindi</option>
          <option value="Hinglish">Hinglish</option>
        </select>

        <h3>Vehicle Details</h3>

        <select
          value={vehicleType}
          onChange={(e) => setVehicleType(e.target.value)}
        >
          <option value="Car">Car</option>
          <option value="Bike">Bike</option>
        </select>

        <input
          value={brand}
          onChange={(e) => setBrand(e.target.value)}
          placeholder="Vehicle Brand (e.g. Honda)"
          required
        />

        <input
          value={model}
          onChange={(e) => setModel(e.target.value)}
          placeholder="Vehicle Model (e.g. City)"
          required
        />

        <input
          value={registration}
          onChange={(e) => setRegistration(e.target.value)}
          placeholder="Registration Number"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Registering..." : "Register Vehicle"}
        </button>

        {message && <p role="status">{message}</p>}
      </form>
    </section>
  );
}

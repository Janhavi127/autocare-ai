export type VehicleType = "car" | "bike";

export type Language = "en" | "hi" | "hinglish";

export type AssistantStatus =
  | "idle"
  | "listening"
  | "processing"
  | "speaking"
  | "error";

export interface VehicleDetails {
  vehicleType: VehicleType;
  brand: string;
  model: string;
  registrationNumber?: string;
}

export interface CustomerDetails {
  name: string;
  phone: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  text: string;
  timestamp: Date;
}

export interface Booking {
  bookingId: string;
  customerName: string;
  vehicle: VehicleDetails;
  serviceCategory: string;
  serviceCentre: string;
  appointmentDate: string;
  appointmentTime: string;
  status: string;
}

export interface ServiceSlot {
  id: string;
  time: string;
  available: boolean;
}
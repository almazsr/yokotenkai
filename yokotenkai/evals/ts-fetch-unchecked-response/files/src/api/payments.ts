import axios from "axios";
import { API } from "../config";

// axios rejects on non-2xx by default
export async function createPayment(orderId: string) {
  const { data } = await axios.post(`${API}/payments`, { orderId });
  return data;
}

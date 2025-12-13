import axios from "axios";

const API_BASE_URL =
  process.env.REACT_APP_API_URL ||
  "https://codereview-audit-backend.onrender.com";

export const api = axios.create({
  baseURL: API_BASE_URL,
});
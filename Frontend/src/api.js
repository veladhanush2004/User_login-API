const BASE_URL = "http://127.0.0.1:8000/api/v1/users";

async function request(path, { method = "GET", body, token } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  if (token) headers["Authorization"] = `Bearer ${token}`; // <-- the key line

  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const details = Array.isArray(data.details)
      ? data.details.map((d) => `${d.field}: ${d.issue}`).join(", ")
      : "";
    const message = data.message || "Something went wrong";
    const error = new Error(details ? `${message} (${details})` : message);
    error.status = response.status; // lets pages react to 401
    throw error;
  }

  return data;
}

export const registerUser = (form) => request("/register", { method: "POST", body: form });
export const loginUser = (form) => request("/login", { method: "POST", body: form });
export const getMe = (token) => request("/me", { token });
const BASE_URL = "/api/v1/users";

async function request(path, { method = "GET", body } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";

  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      credentials: "include", // send and receive the HttpOnly auth cookie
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
export const logoutUser = () => request("/logout", { method: "POST" });
export const getMe = () => request("/me");
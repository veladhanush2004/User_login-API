import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { loginUser } from "../api";
import { hashPassword } from "../hashPassword";

export default function Login() {
  const location = useLocation();
  const navigate = useNavigate();

  const [form, setForm] = useState({ identifier: "", password: "" });
  // Home redirects here with a message such as "token has expired"
  const [error, setError] = useState(location.state?.message || "");
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const passwordHash = await hashPassword(form.password);
      // Build the payload by hand so the raw password can never be in it.
      await loginUser({
        identifier: form.identifier,
        password_hash: passwordHash,
      }); // server sets the cookie
      navigate("/home");
    } catch (err) {
      setError(err.message); // e.g. "invalid credentials"
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <form className="card" onSubmit={handleSubmit}>
        <h2>Login</h2>

        <label>Username or Email</label>
        <input
          name="identifier"
          value={form.identifier}
          onChange={handleChange}
          required
        />

        <label>Password</label>
        <input
          type="password"
          name="password"
          value={form.password}
          onChange={handleChange}
          required
        />

        {error && <p className="message error">{error}</p>}

        <button type="submit" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </button>

        <p className="switch">
          New here? <Link to="/register">Register</Link>
        </p>
      </form>
    </div>
  );
}
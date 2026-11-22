import { useEffect, useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { getMe } from "../api";

export default function Home() {
  const navigate = useNavigate();
  const token = localStorage.getItem("access_token");
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;

    const loadUser = async () => {
      try {
        const data = await getMe(token); // server verifies the token
        setUser(data.user);
      } catch (err) {
        if (err.status === 401 || err.status === 403) {
          // expired, tampered or inactive: clear it and go back to login
          localStorage.removeItem("access_token");
          navigate("/login", { replace: true, state: { message: err.message } });
        } else {
          setError(err.message);
        }
      }
    };

    loadUser();
  }, []);

  if (!token) {
    return <Navigate to="/login" replace />; // must come after the hooks
  }

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    navigate("/login");
  };

  return (
    <div className="page">
      <div className="card">
        <h2>Welcome{user ? `, ${user.username}` : ""}!</h2>

        {error && <p className="message error">{error}</p>}
        {!user && !error && <p>Verifying your session...</p>}

        {user && (
          <>
            <p><strong>User ID:</strong> {user.user_id}</p>
            <p><strong>Email:</strong> {user.email}</p>
            <p className="token">Verified by the server using your JWT.</p>
          </>
        )}

        <button onClick={handleLogout}>Logout</button>
      </div>
    </div>
  );
}
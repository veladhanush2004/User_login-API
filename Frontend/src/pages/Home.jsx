import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMe, logoutUser } from "../api";

export default function Home() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadUser = async () => {
      try {
        const data = await getMe(); // the browser attaches the cookie
        setUser(data.user);
      } catch (err) {
        if (err.status === 401 || err.status === 403) {
          navigate("/login", { replace: true, state: { message: err.message } });
        } else {
          setError(err.message);
        }
      }
    };
    loadUser();
  }, []);

  const handleLogout = async () => {
    try {
      await logoutUser(); // the server clears the cookie
    } finally {
      navigate("/login");
    }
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
            <p className="token">Verified by the server using a secure cookie.</p>
          </>
        )}

        <button onClick={handleLogout}>Logout</button>
      </div>
    </div>
  );
}
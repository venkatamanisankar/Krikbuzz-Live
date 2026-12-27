import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { PredictionWindowProvider } from "./context/PredictionWindowContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Dashboard from "./pages/Dashboard";

function AdminDashboard() {
  const { user } = useAuth();

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#07111f] text-white">
      <div className="rounded-2xl border border-white/10 bg-[#101d2e] p-8">
        <h1 className="text-2xl font-bold text-green-400">Admin Dashboard</h1>
        <p className="mt-3 text-slate-300">Welcome, {user?.username}</p>
      </div>
    </div>
  );
}

function AppRoutes() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#07111f] text-white">
        Loading Krikbuzz Live...
      </div>
    );
  }

  return (
    <Routes>
      <Route path="/" element={<Navigate to={user ? "/dashboard" : "/login"} replace />} />
      <Route path="/login" element={user ? <Navigate to="/dashboard" replace /> : <Login />} />
      <Route path="/signup" element={user ? <Navigate to="/dashboard" replace /> : <Signup />} />

      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<Dashboard />} />
      </Route>

      <Route element={<ProtectedRoute adminOnly />}>
        <Route path="/admin" element={<AdminDashboard />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <PredictionWindowProvider>
          <AppRoutes />
        </PredictionWindowProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;



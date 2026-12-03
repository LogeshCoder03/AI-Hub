
import {
  createBrowserRouter,
  Navigate,
} from "react-router";
import LoginPage from "../features/auth/pages/LoginPage";
import DashboardLayout from "../layouts/DashboardLayout";
import DashboardPage from "../features/dashboard/pages/DashboardPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <Navigate to="/dashboard" replace />,
  },
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    path: "/",
    element: <DashboardLayout />,
    children: [
      {
        path: "dashboard",
        element: <DashboardPage />,
      },
      {
        path: "projects/:projectId",
        element: <div>AI Project</div>,
      },
    ],
  },
]);

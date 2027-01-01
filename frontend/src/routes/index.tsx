
import {
  createBrowserRouter,
  Navigate,
} from "react-router";
import LoginPage from "../features/auth/pages/LoginPage";
import AppLayout from "../layouts/AppLayout";
import DashboardPage from "../pages/DashboardPage";
import DocumentRagPage from "@/pages/DocumentRagPage";
import ConversationalRag from "@/pages/ConversationalRag";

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
    element: <AppLayout />,
    children: [
      {
        path: "dashboard",
        element: <DashboardPage />,
      },
      {
        path: "/rag",
        children:[
            {
                path:"rag-qa",
                element:<DocumentRagPage/>
            },
            {
                path:"conversational-rag",
                element:<ConversationalRag/>
            },
        ]
      },
    ],
  },
]);

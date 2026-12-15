import AppSidebar from "../components/comman/AppSidebar";
import { useState } from "react";
import MainLayout from "./MainLayout";

function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const toggleSidebar=()=>{
    setCollapsed(prev=>!prev)
  }
  return (
    <div className="h-screen flex">
        <AppSidebar
        collapsed={collapsed}
        />
        <MainLayout
        toggleSidebar={toggleSidebar}
        collapsed={collapsed}
        />
    </div>
  );
}

export default DashboardLayout;

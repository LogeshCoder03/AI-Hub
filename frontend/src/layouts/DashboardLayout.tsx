import AppSidebar from "../components/comman/AppSidebar";
import { useState } from "react";
import MainLayout from "./MainLayout";

function DashboardLayout() {
  const [collapsed, setCollapsed] = useState<boolean>(true);
  const toggleSidebar=()=>{
    setCollapsed(prev=>!prev)
  }
  const onChangeCollapse=(newState:boolean)=>{
    setCollapsed(newState)
  }
  return (
    <div className="h-screen flex">
        <AppSidebar
        collapsed={collapsed}
        onChangeCollapse={onChangeCollapse}
        />
        <MainLayout
        toggleSidebar={toggleSidebar}
        collapsed={collapsed}
        />
    </div>
  );
}

export default DashboardLayout;

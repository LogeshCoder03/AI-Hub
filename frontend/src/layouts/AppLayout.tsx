import AppSidebar from "../components/comman/AppSidebar";
import { useState } from "react";
import MainLayout from "./MainLayout";
import { useMobile } from "@/hooks/useMobile";

function AppLayout() {
    const isMobile=useMobile()
  const [collapsed, setCollapsed] = useState<boolean>(isMobile?true:false);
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

export default AppLayout;

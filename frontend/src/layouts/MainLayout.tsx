import { Outlet } from "react-router";
import Header from "../components/comman/header/Header";

const MainLayout = ({
  collapsed,
  toggleSidebar,
}: {
  collapsed: boolean;
  toggleSidebar: () => void;
}) => {
  return (
    <div className="w-full">
      <Header toggleSidebar={toggleSidebar} collapsed={collapsed} />
      <main className="px-4">
        <Outlet />
      </main>
    </div>
  );
};

export default MainLayout;

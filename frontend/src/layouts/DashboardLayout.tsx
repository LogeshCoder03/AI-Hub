import { Outlet } from "react-router";

function DashboardLayout() {
  return (
    <div>
      <header>
        AI Hub
      </header>

      <main>
        <Outlet />
      </main>
    </div>
  );
}

export default DashboardLayout;

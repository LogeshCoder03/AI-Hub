
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";



function SidebarToggle({
  collapsed,
  toggleSidebar,
}: {
  collapsed: boolean;
  toggleSidebar: () => void;
}) {
  return (
    <button
      type="button"
      onClick={toggleSidebar}
      aria-expanded={collapsed}
      aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
      className="flex h-10 w-10 items-center justify-center rounded-xl text-gray-500 transition hover:bg-gray-100 dark:hover:bg-white/5"
    >
      {collapsed ? (
        <PanelLeftOpen size={20} />
      ) : (
        <PanelLeftClose size={20} />
      )}
    </button>
  );
}

export default SidebarToggle;

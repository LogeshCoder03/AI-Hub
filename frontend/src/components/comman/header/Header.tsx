import SidebarToggle from "../SidebarToggle";
import ThemeToggle from "../ThemeToggle";
import GlobalSearch from "./GlobalSearch";
import Notifications from "./Notifications";
import ProfileMenu from "./ProfileMenu";

const Header = ({
  collapsed,
  toggleSidebar,
}: {
  collapsed: boolean;
  toggleSidebar: () => void;
}) => {
  return (
    <header className="flex py-3 px-2 gap-4 items-center justify-between">
      <div className="flex w-full">
        <SidebarToggle collapsed={collapsed} toggleSidebar={toggleSidebar} />

        <GlobalSearch />
      </div>
      <div className="flex items-center ">
        <Notifications />
        <ThemeToggle />
        <ProfileMenu />
      </div>
    </header>
  );
};

export default Header;

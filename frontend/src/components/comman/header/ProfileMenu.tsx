import {
  ChevronDown,
  CreditCard,
  LogOut,
  Settings,
  ShieldCheck,
  SlidersHorizontal,
  UserRound,
} from "lucide-react";
import { useRef, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { Link } from "react-router";
import { useClickOutside } from "@/hooks/useClickOutside";

interface MenuLinkProps {
  to: string;
  icon: React.ReactNode;
  label: string;
  onClick: () => void;
}

function MenuLink({ to, icon, label, onClick }: MenuLinkProps) {
  return (
    <Link
      to={to}
      role="menuitem"
      onClick={onClick}
      className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-indigo-50 hover:text-indigo-700 dark:text-gray-300 dark:hover:bg-indigo-500/10 dark:hover:text-indigo-300"
    >
      {icon}
      {label}
    </Link>
  );
}

const ProfileMenu = () => {
  const [isOpen, setIsOpen] = useState(false);
  const profileRef = useRef<HTMLDivElement>(null);
  useClickOutside({
    ref: profileRef,
    handler: () => {
      setIsOpen(false);
    },
  });
  return (
    <div className="relative" ref={profileRef}>
      <button
        onClick={() => setIsOpen((prev) => !prev)}
        aria-expanded={isOpen}
        aria-haspopup="menu"
        className="flex gap-3 items-center rounded-xl p-2 transition hover:bg-gray-100 dark:hover:bg-white/5"
      >
        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-100 font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300">
          {"A"}
        </div>{" "}
        <div className="hidden text-left sm:block">
          <p className="text-sm font-semibold text-gray-800 dark:text-gray-100">
            username
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-400">{"Role"}</p>
        </div>
        <ChevronDown
          size={16}
          className={`hidden text-gray-500 transition-transform sm:block ${
            isOpen ? "rotate-180" : ""
          }`}
        />
      </button>
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.97 }}
            transition={{ duration: 0.18 }}
            role="menu"
            className="absolute z-50 right-0 top-full origin-top-right overflow-hidden w-72 rounded-2xl border border-gray-200 bg-white shadow-xl dark:border-white/10 dark:bg-[#171827]"
          >
            <div className="border-b border-gray-100 p-4 dark:border-white/10">
              <div className="flex items-center gap-3">
                {false ? (
                  <img
                    src={""}
                    alt={""}
                    className="h-11 w-11 rounded-full object-cover"
                  />
                ) : (
                  <div className="flex h-11 w-11 items-center justify-center rounded-full bg-indigo-100 text-lg font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-300">
                    {"A"}
                  </div>
                )}
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-gray-900 dark:text-white">
                    {"Name"}
                  </p>
                  <p className="truncate text-xs text-gray-500 dark:text-gray-400">
                    {"Email"}
                  </p>
                </div>
              </div>
            </div>
            <div className="space-y-1 p-2">
              <MenuLink
                to="/profile"
                icon={<UserRound size={17} />}
                label="My Profile"
                onClick={() => setIsOpen(false)}
              />

              <MenuLink
                to="/settings"
                icon={<Settings size={17} />}
                label="Account Settings"
                onClick={() => setIsOpen(false)}
              />

              <MenuLink
                to="/preferences"
                icon={<SlidersHorizontal size={17} />}
                label="Preferences"
                onClick={() => setIsOpen(false)}
              />

              <MenuLink
                to="/billing"
                icon={<CreditCard size={17} />}
                label="Billing & Plans"
                onClick={() => setIsOpen(false)}
              />

              <MenuLink
                to="/security"
                icon={<ShieldCheck size={17} />}
                label="Security"
                onClick={() => setIsOpen(false)}
              />
            </div>

            {/* Logout */}
            <div className="border-t border-gray-100 p-2 dark:border-white/10">
              <button
                type="button"
                role="menuitem"
                // onClick={}
                className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-red-600 transition hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-500/10"
              >
                <LogOut size={17} />
                Sign out
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default ProfileMenu;

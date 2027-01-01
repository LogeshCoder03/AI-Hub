import { useRef, useState } from "react";
import { Bell, Check, CheckCheck } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useClickOutside } from "@/hooks/useClickOutside";

interface Notification {
  id: number;
  title: string;
  message: string;
  time: string;
  read: boolean;
  type: "success" | "info" | "warning";
}

const initialNotifications: Notification[] = [
  {
    id: 1,
    title: "Project completed",
    message: "Your AI project has finished processing.",
    time: "2 minutes ago",
    read: false,
    type: "success",
  },
  {
    id: 2,
    title: "New update",
    message: "A new feature is available in AI Hub.",
    time: "1 hour ago",
    read: false,
    type: "info",
  },
  {
    id: 3,
    title: "Usage alert",
    message: "You are approaching your usage limit.",
    time: "Yesterday",
    read: true,
    type: "warning",
  },
];

function NotificationMenu() {
  const [isOpen, setIsOpen] = useState(false);
  const [notifications, setNotifications] = useState(initialNotifications);
  const notificationRef = useRef<HTMLDivElement>(null);
  useClickOutside({
    ref: notificationRef,
    handler: () => {
      setIsOpen(false);
    },
  });

  const unreadCount = notifications.filter(
    (notification) => !notification.read,
  ).length;

  const markAsRead = (id: number) => {
    setNotifications((prev) =>
      prev.map((item) => (item.id === id ? { ...item, read: true } : item)),
    );
  };

  const markAllAsRead = () => {
    setNotifications((prev) => prev.map((item) => ({ ...item, read: true })));
  };

  const typeStyles = {
    success: "bg-emerald-500",
    info: "bg-blue-500",
    warning: "bg-amber-500",
  };

  return (
    <div className="relative" ref={notificationRef}>
      <button
        type="button"
        onClick={() => setIsOpen((prev) => !prev)}
        aria-label="Notifications"
        aria-expanded={isOpen}
        className="relative flex h-10 w-10 items-center justify-center rounded-xl text-gray-500 transition hover:bg-gray-100 dark:hover:bg-white/5"
      >
        <Bell size={20} />

        {unreadCount > 0 && (
          <span className="absolute right-1 top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-red-500 px-1 text-[10px] font-semibold text-white">
            {unreadCount}
          </span>
        )}
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.97 }}
            className="absolute -right-20 top-full z-50 mt-3 w-85 max-w-[calc(100vw-2rem)] overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-xl dark:border-white/10 dark:bg-[#171827]"
          >
            <div className="flex items-center justify-between border-b border-gray-100 p-4 dark:border-white/10">
              <div>
                <h3 className="font-semibold">Notifications</h3>
                <p className="text-xs text-gray-400">
                  {unreadCount} unread notifications
                </p>
              </div>

              <button
                onClick={markAllAsRead}
                disabled={unreadCount === 0}
                className="flex items-center gap-1 text-xs font-medium text-indigo-600 disabled:opacity-40 dark:text-indigo-400"
              >
                <CheckCheck size={15} />
                Mark all read
              </button>
            </div>

            <div className="max-h-96 overflow-y-auto">
              {notifications.length > 0 ? (
                notifications.map((item) => (
                  <div
                    key={item.id}
                    className={`flex gap-3 border-b border-gray-100 p-4 transition dark:border-white/5 ${
                      !item.read ? "bg-indigo-50/50 dark:bg-indigo-500/5" : ""
                    }`}
                  >
                    <div
                      className={`mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full ${typeStyles[item.type]}`}
                    />

                    <div className="min-w-0 flex-1">
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-sm font-semibold">{item.title}</p>

                        {!item.read && (
                          <span className="h-2 w-2 shrink-0 rounded-full bg-indigo-500" />
                        )}
                      </div>

                      <p className="mt-1 text-xs leading-relaxed text-gray-500 dark:text-gray-400">
                        {item.message}
                      </p>

                      <div className="mt-2 flex items-center justify-between">
                        <span className="text-[11px] text-gray-400">
                          {item.time}
                        </span>

                        {!item.read && (
                          <button
                            onClick={() => markAsRead(item.id)}
                            className="flex items-center gap-1 text-xs text-indigo-600 dark:text-indigo-400"
                          >
                            <Check size={13} />
                            Mark read
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <p className="p-8 text-center text-sm text-gray-400">
                  You're all caught up!
                </p>
              )}
            </div>

            <div className="border-t border-gray-100 p-3 text-center dark:border-white/10">
              <button
                onClick={() => setIsOpen(false)}
                className="text-sm font-medium text-indigo-600 dark:text-indigo-400"
              >
                Close notifications
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default NotificationMenu;

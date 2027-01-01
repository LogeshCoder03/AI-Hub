import { useEffect, useRef, useState } from "react";
import { Search, X, Command } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useNavigate } from "react-router";
import { useClickOutside } from "@/hooks/useClickOutside";

const searchItems = [
  { title: "Dashboard", path: "/dashboard", category: "Pages" },
  { title: "AI Projects", path: "/projects", category: "Pages" },
  { title: "Profile", path: "/profile", category: "Account" },
  { title: "Settings", path: "/settings", category: "Account" },
];

function GlobalSearch() {
  const [query, setQuery] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const searchRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  const filteredItems = searchItems.filter((item) =>
    item.title.toLowerCase().includes(query.toLowerCase())
  );

  useClickOutside({ref:searchRef,handler:()=>{
    setIsOpen(false)
  }})

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (
        (event.ctrlKey || event.metaKey) &&
        event.key.toLowerCase() === "k"
      ) {
        event.preventDefault();
        setIsOpen(true);
        inputRef.current?.focus();
      }

      if (event.key === "Escape") {
        setIsOpen(false);
        inputRef.current?.blur();
      }
    };

    const handleOutsideClick = (event: MouseEvent) => {
      if (
        searchRef.current &&
        !searchRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false);
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    document.addEventListener("mousedown", handleOutsideClick);

    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      document.removeEventListener("mousedown", handleOutsideClick);
    };
  }, []);

  const handleSelect = (path: string) => {
    navigate(path);
    setQuery("");
    setIsOpen(false);
  };

  return (
    <div ref={searchRef} className="relative w-full max-w-md">
      <div className="flex items-center gap-3 rounded-xl border border-gray-200 bg-gray-50 px-3 dark:border-white/10 dark:bg-white/5">
        <Search size={18} className="text-gray-400" />

        <input
          ref={inputRef}
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          placeholder="Search anything..."
          className="w-full bg-transparent  py-2.5 text-sm outline-none placeholder:text-gray-400"
        />

        {query ? (
          <button onClick={() => setQuery("")} type="button">
            <X size={16} className="text-gray-400" />
          </button>
        ) : (
          <div className="hidden items-center gap-1 rounded-md border border-gray-200 px-1.5 py-1 text-xs text-gray-400 dark:border-white/10 sm:flex">
            <Command size={12} /> K
          </div>
        )}
      </div>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            className="absolute left-0 top-full z-50 mt-2 w-full overflow-hidden rounded-xl border border-gray-200 bg-white p-2 shadow-xl dark:border-white/10 dark:bg-[#171827]"
          >
            <p className="px-3 py-2 text-xs font-semibold uppercase text-gray-400">
              {query ? "Search results" : "Quick navigation"}
            </p>

            {filteredItems.length > 0 ? (
              filteredItems.map((item) => (
                <button
                  key={item.path}
                  onClick={() => handleSelect(item.path)}
                  className="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left text-sm hover:bg-indigo-50 dark:hover:bg-white/5"
                >
                  <span>{item.title}</span>
                  <span className="text-xs text-gray-400">
                    {item.category}
                  </span>
                </button>
              ))
            ) : (
              <p className="px-3 py-5 text-center text-sm text-gray-400">
                No results found
              </p>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default GlobalSearch;

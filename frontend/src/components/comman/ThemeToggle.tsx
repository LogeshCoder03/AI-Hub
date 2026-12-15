
import { Sun, Moon } from "lucide-react";
import { useTheme } from "../../hooks/useTheme";


function ThemeSwitcher() {
    const {toggleTheme,resolvedTheme}=useTheme()

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={`Switch to ${resolvedTheme === "light" ? "dark" : "light"} theme`}
      className="flex h-10 w-10 items-center justify-center rounded-xl text-gray-500 transition hover:bg-gray-100 dark:hover:bg-white/5"
    >
      {resolvedTheme === "light" ? (
        <Moon size={20} />
      ) : (
        <Sun size={20} />
      )}
    </button>
  );
}

export default ThemeSwitcher;

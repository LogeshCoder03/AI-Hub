import {
  createContext,
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ChangeEvent,
} from "react";

interface ContextProps{
    theme:Theme,
    changeTheme:(newTheme:Theme)=>void
    toggleTheme:()=>void
    resolvedTheme:Theme
    isDark: boolean
}


export const ThemeContext = createContext<ContextProps|null>(null);

type Theme="light"|"dark"|"system"
const STORAGE_KEY = "ai-theme";

const getSystemTheme = ():Theme => {
  return window.matchMedia("(prefers-color-scheme:dark)").matches
    ? "dark"
    : "light";
};

const getInitialTheme = ():Theme => {
  const savedTheme = localStorage.getItem(STORAGE_KEY) as Theme;

  return ["light", "dark", "system"].includes(savedTheme!)
    ? savedTheme
    : "system";
};

const ThemeProvider = ({ children }: { children: React.ReactNode }) => {
  const [theme, setTheme] = useState<Theme>(getInitialTheme);
  const [systemTheme, setSystemtheme] = useState(getSystemTheme);
  const resolvedTheme = theme === "system" ? systemTheme : theme;

  useEffect(() => {
    const root = document.documentElement;
    root.classList.toggle("dark", resolvedTheme === "dark");
    root.style.colorScheme = resolvedTheme!;
  }, [resolvedTheme]);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, theme!);
  }, [theme]);

  useEffect(() => {
    const mediaQuery = window.matchMedia("(prefers-color-scheme: dark)");
    const handleChange = (event:any) => {
        console.log("EEEE",event);
        setSystemtheme(event.matches ? "dark" : "light");
    };
    mediaQuery.addEventListener("change", handleChange);
    return () => mediaQuery.removeEventListener("change", handleChange);
  }, []);

  const changeTheme = useCallback((newTheme:Theme) => {
    if (!["light", "dark", "system"].includes(newTheme)) {
      return;
    }
    setTheme(newTheme);
  }, []);

  const toggleTheme = useCallback(() => {
    setTheme((prev) =>
      prev === "system"
        ? systemTheme === "light"
          ? "dark"
          : "light"
        : prev === "dark"
          ? "light"
          : "dark",
    );
  }, [systemTheme]);

  const values = useMemo(
    () => ({
      theme,
      resolvedTheme,
      changeTheme,
      toggleTheme,
      isDark: resolvedTheme === "dark",
    }),
    [theme, resolvedTheme, changeTheme, toggleTheme],
  );

  return (
    <ThemeContext.Provider value={values}>{children}</ThemeContext.Provider>
  );
};

export default ThemeProvider;

import { Provider } from "react-redux";
import ThemeProvider from "./ThemeProvider";
import { store } from "../services";

interface AppProviderProps {
  children: React.ReactNode;
}

function AppProvider({ children }: AppProviderProps) {
  return (
    <ThemeProvider>
      <Provider store={store}>{children}</Provider>
    </ThemeProvider>
  );
}

export default AppProvider;

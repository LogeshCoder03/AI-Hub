
import { Provider } from "react-redux";
import { store } from "../store";

interface AppProviderProps {
  children: React.ReactNode;
}

function AppProvider({ children }: AppProviderProps) {
  return (
    <Provider store={store}>
      {children}
    </Provider>
  );
}

export default AppProvider;

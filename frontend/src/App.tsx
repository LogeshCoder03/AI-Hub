import { RouterProvider } from "react-router"
import { router } from "./routes"
import AppProvider from "./app/providers/AppProvider"

const App = () => {
  return (
    <AppProvider>
        <RouterProvider router={router}/>
    </AppProvider>
  )
}

export default App
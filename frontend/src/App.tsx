import { BrowserRouter, Routes, Route } from "react-router";
import { Layout } from "./components/Layout";
import { BrowsePage } from "./pages/BrowsePage";
import { FilePage } from "./pages/FilePage";
import { QueryPage } from "./pages/QueryPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<BrowsePage />} />
          <Route path="/browse/*" element={<BrowsePage />} />
          <Route path="/file/*" element={<FilePage />} />
          <Route path="/query" element={<QueryPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

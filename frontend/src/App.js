import React, { useState } from "react";
import { BrowserRouter, Routes, Route, useNavigate } from "react-router-dom";
import { ThemeProvider, CssBaseline, IconButton } from "@mui/material";
import { getTheme } from "./theme";
import Sidebar from "./components/Sidebar";
import Dashboard from "./components/Dashboard";
import SubmitPage from "./components/SubmitPage";
import SubmissionDetail from "./components/SubmissionDetail";
import Brightness4Icon from "@mui/icons-material/Brightness4";
import Brightness7Icon from "@mui/icons-material/Brightness7";

function AppContent() {
  const [page, setPage] = useState("dashboard");
  const [mode, setMode] = useState("dark");
  const navigate = useNavigate();

  const theme = getTheme(mode);

  const handleNavigation = (newPage) => {
    setPage(newPage);
    if (newPage === "dashboard") {
      navigate("/");
    } else if (newPage === "submit") {
      navigate("/submit");
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />

      <div style={{ display: "flex" }}>
        <Sidebar onSelect={handleNavigation} />

        <div style={{ flex: 1, marginLeft: 220 }}>
          {/* Light/Dark Toggle */}
          <div style={{ float: "right", padding: 20 }}>
            <IconButton onClick={() => setMode(mode === "light" ? "dark" : "light")}>
              {mode === "light" ? <Brightness4Icon /> : <Brightness7Icon />}
            </IconButton>
          </div>

          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/submit" element={<SubmitPage />} />
            <Route path="/submission/:id" element={<SubmissionDetail />} />
          </Routes>
        </div>
      </div>
    </ThemeProvider>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}
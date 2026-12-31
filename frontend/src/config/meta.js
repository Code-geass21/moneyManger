import {
  LayoutDashboard,
  ReceiptText,
  Wallet,
  SlidersHorizontal,
  ScrollText,
  CircleHelp,
} from "lucide-react";

export const ICON_MAP = {
  LayoutDashboard,
  ReceiptText,
  Wallet,
  SlidersHorizontal,
  ScrollText,
  CircleHelp,
};

export const FALLBACK_TABS = [
  { key: "dashboard", label: "Dashboard", path: "/dashboard", icon: "LayoutDashboard" },
  { key: "transactions", label: "Transactions", path: "/transactions", icon: "ReceiptText" },
  { key: "accounts", label: "Accounts", path: "/accounts", icon: "Wallet" },
  { key: "settings", label: "Settings", path: "/settings", icon: "SlidersHorizontal" },
  { key: "logs", label: "Logs", path: "/logs", icon: "ScrollText" },
  { key: "help", label: "Help", path: "/help", icon: "CircleHelp" },
];

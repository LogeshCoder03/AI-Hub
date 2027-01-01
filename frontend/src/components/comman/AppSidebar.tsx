import { AnimatePresence, motion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import {
  MessageSquareText,
  RefreshCw,
  Terminal,
  Users,
  Cpu,
  Image as ImageIcon,
  Braces,
  ShieldCheck,
  ChevronDown,
  Computer,
  Database,
  Bot,
  Sparkles,
  SlidersHorizontal,
  FilesIcon,
} from "lucide-react";
import { Link, useLocation } from "react-router";
import { useMobile } from "../../hooks/useMobile";
import { useClickOutside } from "../../hooks/useClickOutside";

interface SidebarSubItems {
  label: string;
  icon: typeof RefreshCw;
  path: string;
}

interface SidebarMainItems {
  id: number;
  icon: typeof RefreshCw;
  prefix: "agentic" | "rag" | "genai" | "fine-tuning" | "guardrails";
  label: "Agentic" | "Rag" | "GenAI" | "Fine Tuning" | "Guardrails";
  items: SidebarSubItems[];
}

const sidebarItems: SidebarMainItems[] = [
  {
    id: 1,
    label: "Rag",
    icon: Database,
    prefix: "rag",
    items: [
      { label: "Document RAG", path: "/rag-qa", icon: FilesIcon },
      {
        label: "Conversational RAG",
        path: "/conversational-rag",
        icon: MessageSquareText,
      },
      { label: "Self-Correcting RAG", path: "/agentic-rag", icon: RefreshCw },
    ],
  },
  {
    id: 2,
    label: "Agentic",
    icon: Bot,
    prefix: "agentic",
    items: [
      { label: "Coding Agent", path: "/coding-agent", icon: Terminal },
      { label: "Multi-Agent Crew", path: "/multi-agent-crew", icon: Users },
    ],
  },
  {
    id: 3,
    label: "GenAI",
    icon: Sparkles,
    prefix: "genai",
    items: [
      {
        label: "Multimodal Pipeline",
        path: "/multimodal-pipeline",
        icon: ImageIcon,
      },
      { label: "Structured Output", path: "/structured-output", icon: Braces },
    ],
  },
  {
    id: 4,
    label: "Fine Tuning",
    icon: SlidersHorizontal,
    prefix: "fine-tuning",
    items: [{ label: "LLM Fine-Tuning", path: "/llm-finetuning", icon: Cpu }],
  },
  {
    id: 5,
    label: "Guardrails",
    icon: ShieldCheck,
    prefix: "guardrails",
    items: [
      {
        label: "Eval & Guardrails",
        path: "/eval-guardrails",
        icon: ShieldCheck,
      },
    ],
  },
];

const AppSidebar = ({
  collapsed,
  onChangeCollapse,
}: {
  collapsed: boolean;
  onChangeCollapse: (newState: boolean) => void;
}) => {
  const [subMenuOpened, setSubMenuOpened] = useState<number[]>([]);
  const sidebarRef = useRef<HTMLDivElement>(null);
  const isMobile = useMobile();
  useEffect(() => {
    setSubMenuOpened(
      Array.from({ length: sidebarItems.length }).map((_, i) => i + 1),
    );
  }, []);
  useClickOutside({
    ref: sidebarRef,
    handler: () => {
      onChangeCollapse(true);
    },
    enabled: isMobile,
  });

  const { pathname } = useLocation();

  return (
    <motion.aside
      initial={false}
      ref={sidebarRef}
      animate={{
        width: !collapsed ? 280 : isMobile ? 0 : 60,
        padding: isMobile && collapsed ? 0 : 1,
      }}
      className={`backdrop-blur-2xl  border-r-sidebar-border/50 border-r shadow-2xl   overflow-hidden flex flex-col gap-4 py-4 px-1 ${isMobile && "fixed  bg-sidebar z-2 h-full"} `}
    >
      <div className="px-3 flex gap-4 items-center my-4">
        <Computer className="shrink-0" />
        <AnimatePresence initial={false}>
          {!collapsed && (
            <motion.span
              initial={{ opacity: 0, width: 0 }}
              animate={{ opacity: 1, width: "auto" }}
              exit={{ opacity: 0, width: 0, backdropFilter: "blur(20px)" }}
              transition={{ duration: 0.3 }}
              className="font-semibold  whitespace-nowrap"
            >
              AI Hub
            </motion.span>
          )}
        </AnimatePresence>
      </div>

      <AnimatePresence initial={false}>
        <motion.div
          initial={{ height: 0, opacity: 0 }}
          animate={{ height: "auto", opacity: 1 }}
          className="flex-1 space-y-2 overflow-y-auto scrollbar-thumb-transparent"
        >
          {sidebarItems.map((item) => (
            <motion.div className="flex flex-col gap-3" key={item.id}>
              <span
                className={`w-full h-8
                  flex items-center
                  rounded-md
                  transition-colors duration-200
                  gap-4 px-3`}
              >
                <item.icon className="shrink-0" size={18} />
                <AnimatePresence initial={false}>
                  {!collapsed && (
                    <motion.span
                      className="font-medium w-full text-sidebar-foreground text-[15px] inline-flex items-center justify-between"
                      initial={{ opacity: 0, x: -8 }}
                      animate={{ opacity: 1, x: 0 }}
                      exit={{ opacity: 0, x: -8 }}
                      transition={{ duration: 0.18 }}
                    >
                      <h2>{item.label}</h2>
                      <motion.button
                        whileHover={{
                          rotate: "180deg",
                        }}
                        transition={{
                          duration: 0.3,
                        }}
                        onClick={() =>
                          setSubMenuOpened((prev) => {
                            if (prev.includes(item.id)) {
                              return prev.filter((i) => i !== item.id);
                            }
                            return [...prev, item.id];
                          })
                        }
                      >
                        <ChevronDown size={16} className="mt-1" />
                      </motion.button>
                    </motion.span>
                  )}
                </AnimatePresence>
              </span>
              <AnimatePresence>
                {subMenuOpened.includes(item.id) && (
                  <motion.div
                    className="flex flex-col"
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.3 }}
                  >
                    {item.items.map((subItem, i) => (
                      <Link
                        key={i}
                        className={`inline-flex relative gap-2 items-center text-sidebar-accent-foreground text-sm py-3  hover:bg-sidebar-accent px-3 rounded-md`}
                        to={`/${item.prefix}/${subItem.path}`}
                      >
                        {pathname === `/${item.prefix}${subItem.path}` && (
                          <motion.div 
                          layoutId="tab" 
                          className="absolute inset-0 bg-sidebar-accent rounded-md -z-1"/>
                        )}
                        <subItem.icon size={16} />{" "}
                        <AnimatePresence initial={false}>
                          {!collapsed && (
                            <motion.span
                              initial={{ opacity: 0, x: -8 }}
                              animate={{ opacity: 1, x: 0 }}
                              exit={{ opacity: 0, x: -8 }}
                              transition={{ duration: 0.18 }}
                            >
                              {subItem.label}
                            </motion.span>
                          )}
                        </AnimatePresence>
                      </Link>
                    ))}
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </motion.div>
      </AnimatePresence>
    </motion.aside>
  );
};

export default AppSidebar;

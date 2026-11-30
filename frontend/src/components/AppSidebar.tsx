import { Scale, SquarePen } from 'lucide-react'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from '@/components/ui/sidebar'
import type { Conversation } from '@/state/history'

type AppSidebarProps = {
  conversations: Conversation[] // newest first
  activeId: string | null
  onSelect: (id: string) => void
  onNew: () => void
}

// Left sidebar: New conversation and the browser-only history, one entry per conversation
// (named after its first question; follow-ups since 2026-11-30).
// No delete, rename or clear buttons (author's rule 2026-11-01: interface only, no extra features).
export function AppSidebar({ conversations, activeId, onSelect, onNew }: AppSidebarProps) {
  const { isMobile, setOpenMobile } = useSidebar()

  function choose(action: () => void) {
    action()
    if (isMobile) setOpenMobile(false) // on a phone the sidebar is a drawer; close it after a choice
  }

  return (
    <Sidebar>
      <SidebarHeader className="gap-3 p-3">
        <div className="flex items-center gap-2 px-2 pt-1">
          <Scale className="size-5" aria-hidden />
          <span className="text-base font-semibold tracking-tight">GetRight</span>
        </div>
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton onClick={() => choose(onNew)}>
              <SquarePen aria-hidden />
              <span>New conversation</span>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>

      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>History</SidebarGroupLabel>
          <nav aria-label="Question history">
            {conversations.length === 0 ? (
              <p className="px-2 py-1 text-xs text-sidebar-foreground/60">Your questions will appear here.</p>
            ) : (
              <SidebarMenu>
                {conversations.map((conversation) => (
                  <SidebarMenuItem key={conversation.id}>
                    <SidebarMenuButton
                      isActive={conversation.id === activeId}
                      aria-current={conversation.id === activeId ? 'page' : undefined}
                      title={conversation.turns[0].query}
                      onClick={() => choose(() => onSelect(conversation.id))}
                    >
                      <span className="truncate">{conversation.turns[0].query.slice(0, 60)}</span>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                ))}
              </SidebarMenu>
            )}
          </nav>
        </SidebarGroup>
      </SidebarContent>

      <SidebarFooter className="p-3">
        <p className="px-2 text-xs leading-5 text-sidebar-foreground/60">
          History is kept in this browser only. Clearing the browser's site data removes it.
        </p>
      </SidebarFooter>
    </Sidebar>
  )
}

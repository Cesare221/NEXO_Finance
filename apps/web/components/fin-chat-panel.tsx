"use client";

import { usePathname } from "next/navigation";
import { isDemoPath } from "@/lib/client-fetch";
import { FinConversation } from "@/components/fin-conversation";

export function FinChatPanel({ open, onClose }: { open: boolean; onClose: () => void }) {
  const demo = isDemoPath(usePathname());
  if (!open) return null;

  return (
    <>
      <button className="fin-panel-scrim" type="button" aria-label="Fechar conversa com o Fin" onClick={onClose} />
      <aside className="fin-panel" aria-label="Painel do Fin">
        {demo ? <div style={{padding:"1rem"}}><button className="button secondary" type="button" onClick={onClose}>Fechar conversa</button><h2>Fin na demonstração</h2><p>IA e mensagens estão indisponíveis. Experimente os formulários de transações, contas, cartões e categorias no menu.</p></div> : <FinConversation compact onClose={onClose} />}
      </aside>
    </>
  );
}

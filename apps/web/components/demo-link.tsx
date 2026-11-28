'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import type { ComponentProps } from 'react';
import { isDemoPath } from '@/lib/client-fetch';
export default function DemoLink(props: ComponentProps<typeof Link>) {
    const pathname = usePathname();
    const href = isDemoPath(pathname) && typeof props.href === 'string' && /^\/(dashboard|contas|cartoes|transacoes|categorias|fin|configuracoes|onboarding)([/#?]|$)/.test(props.href) ? '/demo' + props.href : props.href;
    return <Link {...props} href={href}/>;
}

import { useEffect, type RefObject } from "react"

interface Props<T> {
    ref: RefObject<T | null>,
    handler: (e: MouseEvent | TouchEvent) => void
    enabled?: boolean
}

export const useClickOutside = <T extends HTMLElement>({
    ref,
    handler,
    enabled = true
}: Props<T>) => {
    useEffect(() => {
        if (!enabled) return;

        const listener = (event: MouseEvent | TouchEvent) => {
            const el = ref.current;
            if (!el || el.contains(event.target as Node)) return
            handler(event)
        }
        document.addEventListener("mousedown", listener);
        document.addEventListener("touchstart", listener);
        return () => {
            document.removeEventListener("mousedown", listener);
            document.removeEventListener("touchstart", listener);
        };
    }, [ref, handler, enabled])

}
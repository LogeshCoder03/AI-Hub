import { useEffect, useState } from "react"

const MOBILE_BREAKPOINT = 768


export const useMobile=()=>{ 
    const [isMobile,setIsMobile]=useState<boolean>(false)
    useEffect(()=>{
        const mtx=window.matchMedia(`(max-width: ${MOBILE_BREAKPOINT-1}px)`)
        const onChange=()=>{
            setIsMobile(window.innerWidth < MOBILE_BREAKPOINT)
        }
        mtx.addEventListener("change",onChange)
        setIsMobile(window.innerWidth<MOBILE_BREAKPOINT)
        return ()=> mtx.removeEventListener("change",onChange)
    },[])
    return isMobile
 }
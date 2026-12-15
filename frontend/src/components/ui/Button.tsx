import React from 'react'
import {motion} from 'motion/react'

const Button = ({children}:{children:React.ReactNode}) => {
    return (
        <motion.div 
        whileTap={{
            scale:0.85,
            transition:{
                duration:0.4
            }
        }}
        className='inline-flex border px-4 py-2 cursor-pointer rounded-md bg-primary shadow-xs font-medium text-primary-foreground hover:bg-emerald-300 duration-200 transition'>
            {children}
        </motion.div>
    )
}

export default Button
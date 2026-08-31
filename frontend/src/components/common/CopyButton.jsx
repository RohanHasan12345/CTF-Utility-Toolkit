import { useState } from "react";
import { Copy, Check } from "lucide-react";


function CopyButton({ text }) {

    const [copied, setCopied] = useState(false);


    const handleCopy = async () => {

        if (!text) return;

        try {

            await navigator.clipboard.writeText(text);

            setCopied(true);

            setTimeout(() => {
                setCopied(false);
            }, 1500);

        } catch (error) {

            console.error("Copy failed:", error);
        }
    };


    return (
        <button
            type="button"
            className="copy-button"
            onClick={handleCopy}
            disabled={!text}
        >
            {copied ? (
                <>
                    <Check size={16} />
                    Copied
                </>
            ) : (
                <>
                    <Copy size={16} />
                    Copy
                </>
            )}
        </button>
    );
}


export default CopyButton;
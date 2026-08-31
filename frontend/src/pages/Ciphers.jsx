import CipherTool from "../components/tools/CipherTool";

function Ciphers() {

    return (
        <div className="page">

            <div className="page-header">

                <h1>
                    Ciphers
                </h1>

                <p>
                    Encrypt, decrypt, and analyze common classical
                    ciphers used in CTF challenges.
                </p>

            </div>

            <CipherTool />

        </div>
    );
}

export default Ciphers;
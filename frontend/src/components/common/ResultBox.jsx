import CopyButton from "./CopyButton";

function ResultBox({ result, title = "Result" }) {

    if (!result) {
        return null;
    }

    // ------------------------------------------------------
    // Extract displayable text from API response
    // ------------------------------------------------------

    let displayResult = result;

    if (typeof result === "object") {

        // Most of our APIs return:
        //
        // {
        //     "result": "KHOOR",
        //     ...
        // }
        //
        // In that case, show only the actual result.

        if (
            Object.prototype.hasOwnProperty.call(
                result,
                "result"
            )
        ) {
            displayResult = result.result;
        } else {
            // For APIs that return other objects,
            // display the complete response as formatted JSON.
            displayResult = JSON.stringify(
                result,
                null,
                2
            );
        }
    }

    return (
        <div className="result-box">

            <div className="result-header">

                <h3>{title}</h3>

                <CopyButton text={String(displayResult)} />

            </div>


            <div className="result-content">
                {String(displayResult)}
            </div>

        </div>
    );
}

export default ResultBox;
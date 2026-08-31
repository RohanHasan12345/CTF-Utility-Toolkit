function ErrorMessage({ message }) {

    if (!message) {
        return null;
    }


    return (
        <div className="error-message">

            <strong>Error</strong>

            <span>{message}</span>

        </div>
    );
}


export default ErrorMessage;
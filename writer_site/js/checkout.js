const stripe = Stripe('tu_clave_publica_stripe');
const elements = stripe.elements();

const paymentElement = elements.create('payment');
paymentElement.mount('#payment-element');

const form = document.getElementById('payment-form');
form.addEventListener('submit', async (event) => {
    event.preventDefault();

    const {error} = await stripe.confirmPayment({
        elements,
        confirmParams: {
            return_url: `${window.location.origin}/completion`,
        }
    });

    if (error) {
        const messageDiv = document.getElementById('error-message');
        messageDiv.textContent = error.message;
    }
});

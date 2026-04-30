const startRecordBtn = document.getElementById('start-record-btn');
const resetOrderBtn = document.getElementById('reset-order-btn');
const orderText = document.getElementById('order-text');

startRecordBtn.addEventListener('click', () => {
    procesarOrden();
});

async function procesarOrden() {
    const circle = document.querySelector('.circle-3d'); //Interaccion con cliente
    circle.classList.add('circle-listening'); //Interaccion con cliente

    try {
        // Enviar la orden al backend
        const response = await fetch('/api/process_order/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            throw new Error('Error en la respuesta del API: ' + response.statusText);
        }

        //Interaccion con cliente
        setTimeout(() => { 
            circle.classList.remove('circle-listening'); 
            circle.classList.add('circle-responding'); 
        }, 500); 

        const data = await response.json();
        orderText.innerText = `AsistenteIA: ${data.response}`;

        //Interaccion con cliente
        setTimeout(() => {
            circle.classList.remove('circle-responding');
        }, 10000);


        // Mostrar el botón de reinicio
        resetOrderBtn.style.display = 'inline-block';
    } catch (error) {
        console.error('Error al procesar la orden:', error); //Imprimir por consola (para pruebas)
        orderText.innerText = 'Hubo un problema con el procesamiento de tu orden.';
        circle.classList.remove('circle-listening'); 
        circle.classList.add('circle-error'); 

        setTimeout(() => {
            circle.classList.remove('circle-error');
        }, 500);
    }
}

resetOrderBtn.addEventListener('click', () => {
    // Recargar la página para reiniciar todo
    location.reload();
});

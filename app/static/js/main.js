document.addEventListener('DOMContentLoaded', function() {
    // Add to watchlist
    document.querySelectorAll('.add-watchlist').forEach(button => {
        button.addEventListener('click', function() {
            const coinData = {
                coin_id: this.dataset.id,
                coin_symbol: this.dataset.symbol,
                coin_name: this.dataset.name
            };

            fetch('/add_to_watchlist', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(coinData)
            })
            .then(response => response.json())
            .then(data => {
                alert(data.message);
                if (data.message === "Added to watchlist") {
                    this.classList.remove('btn-outline-primary');
                    this.classList.add('btn-success');
                    this.innerText = 'Added';
                    this.disabled = true;
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });

    // Remove from watchlist
    document.querySelectorAll('.remove-watchlist').forEach(button => {
        button.addEventListener('click', function() {
            const coinId = this.dataset.id;

            fetch('/remove_from_watchlist', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ coin_id: coinId })
            })
            .then(response => response.json())
            .then(data => {
                if (data.message === "Removed from watchlist") {
                    document.getElementById(`row-${coinId}`).remove();
                    if (document.querySelectorAll('tbody tr').length === 0) {
                        location.reload(); // Refresh to show "empty" message
                    }
                }
            })
            .catch(error => console.error('Error:', error));
        });
    });
});

document.addEventListener('DOMContentLoaded', () => {
    const gridElement = document.getElementById('grid');
    const planBtn = document.getElementById('plan-btn');
    const resetBtn = document.getElementById('reset-btn');
    const statusText = document.getElementById('system-status');

    let gridData = []; // 2D array
    let startPoint = null; // {r, c}
    let endPoint = null;   // {r, c}
    let isPathFound = false;

    // Fetch Initial Grid
    fetch('/api/grid')
        .then(response => response.json())
        .then(data => {
            gridData = data;
            renderGrid(gridData);
        });

    function renderGrid(grid, path = []) {
        gridElement.innerHTML = ''; // Clear previous
        const rows = grid.length;
        const cols = grid[0].length;

        // Set Grid Template
        gridElement.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;

        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                const cell = document.createElement('div');
                cell.classList.add('grid-cell');
                cell.dataset.r = r;
                cell.dataset.c = c;

                // Set classes based on state
                if (grid[r][c] === 1) {
                    cell.classList.add('obstacle');
                }

                if (startPoint && startPoint.r === r && startPoint.c === c) {
                    cell.classList.add('start');
                    cell.innerText = 'R'; // Robot
                    cell.style.display = 'flex';
                    cell.style.alignItems = 'center';
                    cell.style.justifyContent = 'center';
                    cell.style.color = '#fff';
                    cell.style.fontWeight = 'bold';
                }

                if (endPoint && endPoint.r === r && endPoint.c === c) {
                    cell.classList.add('end');
                }

                // Add click listener
                cell.addEventListener('click', () => handleCellClick(r, c));

                gridElement.appendChild(cell);
            }
        }
    }

    function handleCellClick(r, c) {
        if (isPathFound) return; // Reset first

        // Ignore obstacles
        if (gridData[r][c] === 1) return;

        // Toggle logic
        if (!startPoint) {
            startPoint = { r, c };
            updateStatus("Select Destination");
        } else if (!endPoint) {
            // Can't be same as start
            if (startPoint.r === r && startPoint.c === c) return;
            endPoint = { r, c };
            updateStatus("Ready to Plan");
        } else {
            // Usually reset or move end? Let's keep it simple: clear and start over or do nothing
            // For now: nothing
        }

        // Re-render to show selection
        renderGrid(gridData);
    }

    planBtn.addEventListener('click', () => {
        if (!startPoint || !endPoint) {
            alert("Please select both a Start point and a Destination.");
            return;
        }

        updateStatus("Planning Path...", "planning");

        fetch('/api/plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                start: [startPoint.r, startPoint.c],
                end: [endPoint.r, endPoint.c],
                grid: gridData
            })
        })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    updateStatus("Path Found!");
                    isPathFound = true;
                    visualizePath(data.path);
                } else {
                    updateStatus("No Path Found!", "error");
                    alert("Could not find a path!");
                }
            })
            .catch(err => {
                console.error(err);
                updateStatus("Error", "error");
            });
    });

    async function visualizePath(path) {
        // Path is list of [r, c]
        // Animated rendering
        const cells = document.querySelectorAll('.grid-cell');
        const cols = gridData[0].length;

        for (let i = 0; i < path.length; i++) {
            const [r, c] = path[i];

            // Skip start/end for base color (but maybe overlay?)
            // We want to see the path flow

            const index = r * cols + c;
            const cell = cells[index];

            if (!cell.classList.contains('start') && !cell.classList.contains('end')) {
                cell.classList.add('path');
                // Optional: tiny delay for animation
                await new Promise(res => setTimeout(res, 50));
            }
        }
    }

    resetBtn.addEventListener('click', () => {
        startPoint = null;
        endPoint = null;
        isPathFound = false;
        gridData = [];
        updateStatus("Ready");

        // Reload clean grid
        fetch('/api/grid')
            .then(response => response.json())
            .then(data => {
                gridData = data;
                renderGrid(gridData);
            });
    });

    function updateStatus(msg, type = 'ready') {
        statusText.innerText = msg;
        statusText.className = `value ${type}`;
    }
});

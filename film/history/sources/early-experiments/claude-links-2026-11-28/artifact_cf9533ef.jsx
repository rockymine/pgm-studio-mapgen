// CTW Layout Designer (With Basic Selection) — published artifact cf9533ef-c4f5-419f-963c-d840cc0f76e8, type application/vnd.ant.react
import React, { useState, useEffect, useRef } from 'react';

const GRID_SIZE = 20;
const CELL_SIZE = 25;

const AREA_TYPES = {
  EMPTY: { name: 'Empty', color: '#ffffff' },
  WOOLROOM: { name: 'Woolroom', color: '#ff0000' },
  SPAWN: { name: 'Spawn', color: '#00ff00' },
  BUILDABLE_VOID: { name: 'Buildable Void', color: '#cccccc' },
  LANE: { name: 'Lane', color: '#ffff00' },
};

const MODES = {
  DRAW: 'draw',
  SELECT: 'select',
};

const CTWLayoutDesigner = () => {
  const [selectedType, setSelectedType] = useState('EMPTY');
  const [grid, setGrid] = useState(Array(GRID_SIZE).fill().map(() => Array(GRID_SIZE).fill('EMPTY')));
  const [mode, setMode] = useState(MODES.DRAW);
  const [selection, setSelection] = useState(null);
  const canvasRef = useRef(null);

  useEffect(() => {
    drawGrid();
  }, [grid, selection, mode]);

  const drawGrid = () => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw grid cells
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        ctx.fillStyle = AREA_TYPES[grid[y][x]].color;
        ctx.fillRect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
        ctx.strokeRect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
      }
    }

    // Draw selection
    if (selection) {
      ctx.strokeStyle = 'blue';
      ctx.lineWidth = 2;
      const [x1, y1, x2, y2] = selection;
      const startX = Math.min(x1, x2);
      const startY = Math.min(y1, y2);
      const width = Math.abs(x2 - x1) + 1;
      const height = Math.abs(y2 - y1) + 1;
      ctx.strokeRect(startX * CELL_SIZE, startY * CELL_SIZE, width * CELL_SIZE, height * CELL_SIZE);
    }
  };

  const handleCellChange = (x, y) => {
    if (x >= 0 && x < GRID_SIZE && y >= 0 && y < GRID_SIZE) {
      const newGrid = [...grid];
      newGrid[y][x] = selectedType;
      setGrid(newGrid);
    }
  };

  const handleCanvasClick = (event) => {
    const rect = canvasRef.current.getBoundingClientRect();
    const x = Math.floor((event.clientX - rect.left) / CELL_SIZE);
    const y = Math.floor((event.clientY - rect.top) / CELL_SIZE);

    if (mode === MODES.DRAW) {
      handleCellChange(x, y);
    } else if (mode === MODES.SELECT) {
      if (!selection) {
        setSelection([x, y, x, y]);
      } else {
        setSelection([selection[0], selection[1], x, y]);
      }
    }
  };

  const handleClear = () => {
    setGrid(Array(GRID_SIZE).fill().map(() => Array(GRID_SIZE).fill('EMPTY')));
    setSelection(null);
  };

  return (
    <div style={{padding: '1rem'}}>
      <h2 style={{fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '1rem'}}>CTW Layout Designer</h2>
      <div style={{marginBottom: '1rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap'}}>
        {Object.entries(AREA_TYPES).map(([key, { name, color }]) => (
          <button
            key={key}
            onClick={() => { setSelectedType(key); setMode(MODES.DRAW); setSelection(null); }}
            style={{
              padding: '0.5rem',
              backgroundColor: selectedType === key && mode === MODES.DRAW ? color : '#f0f0f0',
              border: `2px solid ${color}`,
              borderRadius: '4px',
              cursor: 'pointer',
              color: selectedType === key && mode === MODES.DRAW ? (color === '#ffffff' ? 'black' : 'white') : 'black'
            }}
          >
            {name}
          </button>
        ))}
        <button 
          onClick={() => { setMode(MODES.SELECT); setSelection(null); }} 
          style={{
            padding: '0.5rem', 
            backgroundColor: mode === MODES.SELECT ? '#3490dc' : '#f0f0f0', 
            color: mode === MODES.SELECT ? 'white' : 'black', 
            border: '2px solid #3490dc', 
            borderRadius: '4px', 
            cursor: 'pointer'
          }}
        >
          Select
        </button>
      </div>
      <canvas
        ref={canvasRef}
        width={GRID_SIZE * CELL_SIZE}
        height={GRID_SIZE * CELL_SIZE}
        onClick={handleCanvasClick}
        style={{border: '1px solid #ccc', marginBottom: '1rem'}}
      />
      <button 
        onClick={handleClear} 
        style={{padding: '0.5rem 1rem', backgroundColor: '#3490dc', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}
      >
        Clear Grid
      </button>
    </div>
  );
};

export default CTWLayoutDesigner;
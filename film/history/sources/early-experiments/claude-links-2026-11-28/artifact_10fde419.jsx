// Custom Grid Graph Visualization — published artifact 10fde419-68e2-4338-b256-8d99d3cf9678, type application/vnd.ant.react
import React, { useState, useEffect } from 'react';
import _ from 'lodash';

const CustomGridGraph = () => {
  const GRID_SIZE = 10;
  const NUM_POINTS = 5;
  
  // State for storing selected points and paths
  const [selectedPoints, setSelectedPoints] = useState([]);
  const [paths, setPaths] = useState([]);
  
  // Generate random points
  const generateRandomPoints = () => {
    const points = [];
    while (points.length < NUM_POINTS) {
      const point = {
        x: Math.floor(Math.random() * GRID_SIZE),
        y: Math.floor(Math.random() * GRID_SIZE)
      };
      // Check if point already exists
      if (!points.some(p => p.x === point.x && p.y === point.y)) {
        points.push(point);
      }
    }
    return points;
  };
  
  // Calculate modified Manhattan distance with one turn
  const calculateModifiedDistance = (p1, p2) => {
    // Try both possible paths (horizontal then vertical, vertical then horizontal)
    const path1 = [
      { x: p1.x, y: p1.y },
      { x: p2.x, y: p1.y },
      { x: p2.x, y: p2.y }
    ];
    
    const path2 = [
      { x: p1.x, y: p1.y },
      { x: p1.x, y: p2.y },
      { x: p2.x, y: p2.y }
    ];
    
    const dist1 = Math.abs(p2.x - p1.x) + Math.abs(p2.y - p1.y);
    
    return {
      distance: dist1,
      paths: [path1, path2]
    };
  };
  
  // Find minimum spanning tree using Kruskal's algorithm
  const findMinimumSpanningTree = (points) => {
    // Generate all possible edges with their distances
    const edges = [];
    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        const { distance, paths } = calculateModifiedDistance(points[i], points[j]);
        edges.push({
          start: points[i],
          end: points[j],
          distance,
          paths
        });
      }
    }
    
    // Sort edges by distance
    edges.sort((a, b) => a.distance - b.distance);
    
    // Initialize disjoint set for each point
    const parent = new Map();
    points.forEach(p => parent.set(`${p.x},${p.y}`, `${p.x},${p.y}`));
    
    // Find function for disjoint set
    const find = (point) => {
      const key = `${point.x},${point.y}`;
      if (parent.get(key) !== key) {
        parent.set(key, find({ x: parseInt(parent.get(key).split(',')[0]), y: parseInt(parent.get(key).split(',')[1]) }));
      }
      return parent.get(key);
    };
    
    // Union function for disjoint set
    const union = (p1, p2) => {
      const root1 = find(p1);
      const root2 = find(p2);
      if (root1 !== root2) {
        parent.set(root1, root2);
        return true;
      }
      return false;
    };
    
    // Build MST
    const mstPaths = [];
    edges.forEach(edge => {
      if (union(edge.start, edge.end)) {
        // Choose the shorter path between the two possible paths
        const shorterPath = edge.paths[0];
        mstPaths.push(shorterPath);
      }
    });
    
    return mstPaths;
  };
  
  // Initialize the grid
  useEffect(() => {
    const points = generateRandomPoints();
    setSelectedPoints(points);
    const mstPaths = findMinimumSpanningTree(points);
    setPaths(mstPaths);
  }, []);
  
  // Determine cell color
  const getCellColor = (x, y) => {
    // Check if cell is a selected point
    if (selectedPoints.some(p => p.x === x && p.y === y)) {
      return 'bg-black';
    }
    
    // Check if cell is part of a path
    for (const path of paths) {
      if (path.some(p => p.x === x && p.y === y)) {
        return 'bg-blue-500';
      }
    }
    
    return 'bg-white';
  };
  
  return (
    <div className="p-4">
      <div className="grid grid-cols-10 gap-1 w-96 h-96">
        {_.range(GRID_SIZE).map(y => (
          _.range(GRID_SIZE).map(x => (
            <div
              key={`${x}-${y}`}
              className={`border border-gray-300 aspect-square ${getCellColor(x, y)}`}
            />
          ))
        ))}
      </div>
      <button 
        className="mt-4 px-4 py-2 bg-blue-500 text-white rounded"
        onClick={() => {
          const points = generateRandomPoints();
          setSelectedPoints(points);
          const mstPaths = findMinimumSpanningTree(points);
          setPaths(mstPaths);
        }}
      >
        Generate New Graph
      </button>
    </div>
  );
};

export default CustomGridGraph;
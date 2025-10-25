document.addEventListener('DOMContentLoaded', () => {
    const svg = d3.select("#rtree-svg");
    const width = svg.node().getBoundingClientRect().width;
    const height = svg.node().getBoundingClientRect().height;

    const treeContainer = d3.select("#tree-container");

    const addPointForm = document.getElementById('add-point-form');
    const deletePointForm = document.getElementById('delete-point-form');

    async function fetchTreeData() {
        try {
            const response = await fetch('/api/tree');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            renderTree(data);
            renderHierarchicalStructure(data);
        } catch (error) {
            console.error("Failed to fetch tree data:", error);
        }
    }

    function renderTree(data) {
        svg.selectAll("*").remove();

        const allPoints = data.nodes.filter(d => d.is_point);
        if (allPoints.length === 0) return;

        const xExtent = d3.extent(allPoints, d => d.x);
        const yExtent = d3.extent(allPoints, d => d.y);

        const xScale = d3.scaleLinear().domain(xExtent).range([50, width - 50]);
        const yScale = d3.scaleLinear().domain(yExtent).range([height - 50, 50]);

        const colorScale = d3.scaleSequential(d3.interpolateViridis)
            .domain([0, d3.max(data.nodes, d => d.depth) || 1]);

        // Draw bounding boxes
        svg.selectAll("rect")
            .data(data.nodes.filter(d => d.bbox && !d.is_point))
            .enter()
            .append("rect")
            .attr("x", d => xScale(d.bbox.min_x))
            .attr("y", d => yScale(d.bbox.max_y))
            .attr("width", d => xScale(d.bbox.max_x) - xScale(d.bbox.min_x))
            .attr("height", d => yScale(d.bbox.min_y) - yScale(d.bbox.max_y))
            .style("fill", "none")
            .style("stroke", d => colorScale(d.depth))
            .style("stroke-width", 2);

        // Draw points and their coordinates
        const pointsGroup = svg.selectAll("g.point")
            .data(allPoints)
            .enter()
            .append("g")
            .attr("class", "point")
            .attr("transform", d => `translate(${xScale(d.x)},${yScale(d.y)})`);

        pointsGroup.append("circle")
            .attr("r", 5)
            .style("fill", "blue");

        pointsGroup.append("text")
            .attr("dy", -10)
            .attr("text-anchor", "middle")
            .text(d => `(${d.x}, ${d.y})`)
            .style("font-size", "10px");
    }

    function renderHierarchicalStructure(data) {
        treeContainer.html(""); // Clear previous structure

        if (data.nodes.length === 0) {
            treeContainer.append("p").text("Tree is empty.");
            return;
        }

        const root = d3.stratify()
            .id(d => d.id)
            .parentId(d => data.links.find(l => l.target === d.id)?.source)
            (data.nodes);

        // Define dynamic sizing constants
        const nodeWidth = 100;
        const nodeHeight = 150;
        const horizontalPadding = 50;
        const verticalPadding = 50;

        // Calculate the required size based on tree structure
        const numLeaves = root.leaves().length;
        const treeDepth = root.height;
        
        const requiredWidth = Math.max(numLeaves * nodeWidth, 700);
        const requiredHeight = (treeDepth + 1) * nodeHeight;

        // Set the layout size
        const treeLayout = d3.tree().size([requiredWidth, requiredHeight]);
        treeLayout(root);

        // Create SVG with dynamic dimensions
        const svg = treeContainer.append("svg")
            .attr("width", requiredWidth + horizontalPadding * 2)
            .attr("height", requiredHeight + verticalPadding * 2);

        const g = svg.append("g")
            .attr("transform", `translate(${horizontalPadding}, ${verticalPadding})`);

        g.selectAll('.link')
            .data(root.links())
            .enter()
            .append('path')
            .attr('class', 'link')
            .attr('d', d3.linkVertical()
                .x(d => d.x)
                .y(d => d.y))
            .style("fill", "none")
            .style("stroke", "#555");

        const node = g.selectAll('.node')
            .data(root.descendants())
            .enter()
            .append('g')
            .attr('class', 'node')
            .attr('transform', d => `translate(${d.x},${d.y})`);

        node.append('circle')
            .attr('r', 30)
            .style("fill", d => {
                if (d.data.is_point) return "#16a085"; // Teal for points
                if (d.data.is_leaf) return "#e67e22";   // Orange for leaf nodes
                return "#8e44ad";                      // Purple for internal nodes
            });

        const text = node.append('text')
            .attr('text-anchor', 'middle')
            .style("fill", d => d.data.is_leaf ? "#333" : "white")
            .style("font-size", "8px")
            .style("font-weight", "bold");

        // Add Node Type (Internal, Leaf, Point)
        text.append("tspan")
            .attr("x", 0)
            .attr("dy", (d) => {
                if (d.data.is_point || d.data.is_leaf) return '0.3em';
                return "-0.6em";
            })
            .text(d => {
                if (d.data.is_point) return "Point";
                if (d.data.is_leaf) return "Leaf";
                return "Internal";
            });
        
        // Add Point Coordinates
        text.filter(d => d.data.is_point)
            .append("tspan")
            .attr("x", 0)
            .attr("dy", "1.2em")
            .text(d => d.data.name);

        // Add Bounding Box for Internal Nodes
        const internalNodeText = text.filter(d => d.children && d.data.bbox);

        internalNodeText.append("tspan")
            .attr("x", 0)
            .attr("dy", "1.2em")
            .text(d => `min: (${d.data.bbox.min_x.toFixed(0)}, ${d.data.bbox.min_y.toFixed(0)})`);
        
        internalNodeText.append("tspan")
            .attr("x", 0)
            .attr("dy", "1.2em")
            .text(d => `max: (${d.data.bbox.max_x.toFixed(0)}, ${d.data.bbox.max_y.toFixed(0)})`);
    }

    addPointForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const x = parseFloat(addPointForm.x.value);
        const y = parseFloat(addPointForm.y.value);

        try {
            const response = await fetch('/api/points', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ x, y })
            });
            if (response.ok) {
                addPointForm.reset();
                fetchTreeData();
            } else {
                console.error("Failed to add point");
            }
        } catch (error) {
            console.error("Error adding point:", error);
        }
    });

    deletePointForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const x = parseFloat(deletePointForm.x.value);
        const y = parseFloat(deletePointForm.y.value);

        try {
            const response = await fetch('/api/points', {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ x, y })
            });
            if (response.ok) {
                deletePointForm.reset();
                fetchTreeData();
            } else {
                const errorData = await response.json();
                alert(`Failed to delete point: ${errorData.detail}`);
            }
        } catch (error) {
            console.error("Error deleting point:", error);
        }
    });

    // Initial fetch
    fetchTreeData();
});

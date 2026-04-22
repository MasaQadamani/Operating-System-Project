import heapq
import re
from collections import deque

class Process:
    def __init__(self, PID, arrival_time, priority, bursts):
        self.PID = int(PID)
        self.arrival_time = int(arrival_time)
        self.priority = int(priority)
        self.total_CPU_time = 0
        self.total_IO_time = 0
        self.bursts = self.parse_bursts(bursts)
        self.current_burst_index = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.requestingResource = 0
        self.waitingIO = 0
        self.waitingQueueArrival=0
        self.end_time = 0
        self.parsed_temp= self.parse_bursts(bursts)
        


    def parse_bursts(self, bursts):
        parsed_bursts = []
        total_cpu_time = 0
        total_io_time = 0

        for burst in bursts:
            burst = burst.replace("{", "").replace("}", "").replace(" ", "")
            parts = burst.split(",")
            for part in parts:
                if part.startswith("CPU"):
                    if part[3] == "R":
                        resource = int(re.findall(r'\d+', part)[0])
                        parsed_bursts.append(("R", resource))
                    else:
                        cpu_time = int(re.findall(r'\d+', part)[0])
                        total_cpu_time += cpu_time
                        parsed_bursts.append(("CPU", cpu_time))
                elif part.startswith("R"):
                    resource = int(re.findall(r'\d+', part)[0])
                    parsed_bursts.append(("R", resource))
                elif part.startswith("F"):
                    release = int(re.findall(r'\d+', part)[0])
                    parsed_bursts.append(("F", release))
                elif part.startswith("IO"):
                    io_time = int(re.findall(r'\d+', part)[0])
                    total_io_time += io_time
                    parsed_bursts.append(("IO", io_time))
                elif part.isdigit():
                    cpu_time = int(part)
                    total_cpu_time += cpu_time
                    parsed_bursts.append(("CPU", int(part)))
        #print(parsed_bursts)
        self.total_CPU_time = total_cpu_time
        self.total_IO_time = total_io_time
        return parsed_bursts

    def __lt__(self, other):
        return (self.arrival_time, self.priority, self.PID) < (other.arrival_time, other.priority, other.PID)

    def __eq__(self, other):
        return self.PID == other.PID


class Scheduler:
    def __init__(self):
        self.processes = []
        self.ready_queue = []
        self.arrivals = []
        self.finished_processes = []
        self.current_time = 0
        self.Gantt_Chart = []
        self.waiting_queue = []
        self.resources = [None] * 4  # Assume 4 resources for example
        self.deadlocks = []
        self.quantum = 10

    def readfile(self, filename):
        with open(filename, 'r') as file:
            for line in file:
                elements = line.strip().split()
                pid, arrival, priority, *bursts = elements
                process = Process(pid, arrival, priority, bursts)
                self.processes.append(process)
                heapq.heappush(self.arrivals, (process.arrival_time, process))

    def Run(self):
        self.current_time = 0
    
        while len(self.finished_processes) < len(self.processes):
            # Move arrived processes to the ready queue
            while self.arrivals and self.arrivals[0][0] <= self.current_time:
                _, process = heapq.heappop(self.arrivals)
                heapq.heappush(self.ready_queue, (process.priority, process))
                

                
            for p in self.waiting_queue[:]:  
                if p.waitingQueueArrival + p.waitingIO <= self.current_time:
                    heapq.heappush(self.ready_queue, (p.priority, p))
                    self.waiting_queue.remove(p)
                    p.waitingIO=0
                    p.waitingQueueArrival=0
            for p in self.waiting_queue[:]:  
                if p.waitingQueueArrival + p.waitingIO <= self.current_time:
                    heapq.heappush(self.ready_queue, (p.priority, p))
                    self.waiting_queue.remove(p)
                    p.waitingIO=0
                    p.waitingQueueArrival=0
            # Process ready queue
            while self.ready_queue:

                same_priority_processes = []
                for p in same_priority_processes:
                        same_priority_processes.remove(p)
                _, first_process = heapq.heappop(self.ready_queue)
                if first_process  in self.finished_processes:
                    continue
                same_priority_processes.append(first_process)
                
                # Collect all processes with the same priority
                while self.ready_queue and self.ready_queue[0][0] == first_process.priority:
                    _, process = heapq.heappop(self.ready_queue)
                    same_priority_processes.append(process)
                
               
             
                self.execute_round_robin(same_priority_processes)  #Round robin execution for multiple processes
                  

            # Increment time for the next iteration
            if not self.ready_queue:
                if self.arrivals:
                    next_arrival_time = self.arrivals[0][0]
                    if next_arrival_time > self.current_time:
                        self.increaseCurrentTime(next_arrival_time - self.current_time)
                elif self.waiting_queue:
                    next_io_completion = min(p.waitingQueueArrival + p.waitingIO for p in self.waiting_queue)
                    self.increaseCurrentTime(next_io_completion - self.current_time)

        self.print_statistics()

    def print_statistics(self):
        for g in self.Gantt_Chart:
            print(f" PID:  {g[1]}   start: {g[0]}  end:   {g[2]}")
            for process in self.finished_processes:
                if process.PID == g[1]:
                    process.end_time=g[2]
                else:
                    continue    
                                      
        print("\n-------Gantt Chart------")
        print("PID    Start    END")
        print("---------------------------")
        i = 0
        while i < len(self.Gantt_Chart):
            pid = self.Gantt_Chart[i][1]
            start = self.Gantt_Chart[i][0]
            end = self.Gantt_Chart[i][2]

            while pid == self.Gantt_Chart[i][1]:
                end = self.Gantt_Chart[i][2]
                i += 1
                if i < len(self.Gantt_Chart):
                    continue
                else:
                    break
            print(f"{pid}      {start}      {end}")

        total_waiting_time = 0
        total_turnaround_time = 0
        for process in self.processes:
            process.turnaround_time = process.end_time - process.arrival_time  # Use end_time
            process.waiting_time = process.turnaround_time - process.total_CPU_time - process.total_IO_time

            total_waiting_time += process.waiting_time
            total_turnaround_time += process.turnaround_time

        avg_waiting_time = total_waiting_time / len(self.processes)
        avg_turnaround_time = total_turnaround_time / len(self.processes)
        print(f"Finished Execution At Time {self.current_time}")
        print(f"\nAverage Waiting Time: {avg_waiting_time:.2f}")
        print(f"Average Turnaround Time: {avg_turnaround_time:.2f}")


    def execute_round_robin(self, processes):
        #print(f"Executing processes: {[p.PID for p in processes]}")
        tempProcesses= processes
        queue = deque(processes)
        time_slice = self.quantum 

        while queue:
            process = queue.popleft()
            if process in self.waiting_queue:
                continue

            # Check if the process has completed all its bursts
            if process.current_burst_index >= len(process.bursts):
                #print(f"Process {process.PID} completed.")
                self.finished_processes.append(process)
                continue

            burst = process.bursts[process.current_burst_index]

            if burst[0] == "CPU":
                if burst[1] > time_slice:
                    # Execute partial CPU burst
                    
                    self.Gantt_Chart.append((self.current_time, process.PID, self.current_time+time_slice))
                    self.increaseCurrentTime(time_slice)
                    process.bursts[process.current_burst_index] = ("CPU", burst[1] - time_slice)
                    queue.append(process)  # Re-queue 
                else:
                    # Complete the CPU burst
                    
                    self.Gantt_Chart.append((self.current_time, process.PID, self.current_time+burst[1]))
                    self.increaseCurrentTime(burst[1])
                    process.current_burst_index += 1

                    # Check the next burst
                    if process.current_burst_index < len(process.bursts):
                        next_burst = process.bursts[process.current_burst_index]
                        if next_burst[0] == "IO":
                            
                            process.waitingIO = next_burst[1]
                            process.waitingQueueArrival = self.current_time
                            self.waiting_queue.append(process)
                            process.current_burst_index += 1
                        else:
                            queue.append(process)  # Re-queue for next CPU burst or resource request
                    else:
                        #print(f"Process {process.PID} completed.")
                        self.finished_processes.append(process)

            elif burst[0] == "IO":
                # Move process to IO waiting queue
               
                process.waitingIO = burst[1]
                process.waitingQueueArrival = self.current_time
                self.waiting_queue.append(process)
                process.current_burst_index += 1

            elif burst[0] == "R":
                # Handle resource request
                
                process.requestingResource = burst[1]
                #Detection
                if(self.has_deadlock(tempProcesses)):
                    self.Recovery(tempProcesses)
                else:
                    if self.resources[process.requestingResource] is not None:
                       
                        
                        self.waiting_queue.append(process)
                        process.current_burst_index += 1
                    else:
                       
                        self.resources[process.requestingResource] = process.PID
                        process.current_burst_index += 1
                        process.requestingResource=0
                        if process.current_burst_index < len(process.bursts):
                            queue.append(process)  # Re-queue if not completed
                        else:
                           
                            self.finished_processes.append(process)

            elif burst[0] == "F":
                # Handle resource release
                
                self.release(process)
                process.current_burst_index += 1
                if process.current_burst_index < len(process.bursts):
                    queue.append(process)  # Re-queue 
                else:
                    
                    self.finished_processes.append(process)
                    process.finishedAt = self.current_time

            
    def release(self, process):

        #Release all resources held by the given process.
     
        for i, holder in enumerate(self.resources):
            if holder == process.PID:  # If the resource is held by this process
                
                self.resources[i] = None  # Free the resource

                # Check if any waiting process needs this resource
                for waiting_process in self.waiting_queue[:]:
                    if waiting_process.requestingResource == i:
                        
                        self.waiting_queue.remove(waiting_process)
                        heapq.heappush(self.ready_queue, (waiting_process.priority, waiting_process))


    def makingEdges(self, processes):
        edges = []  # Initialize an empty list for edges
        graph_str = ""  # String representation of the graph

        for p in processes:
            # Add edge from process to requested resource
            if p.requestingResource != 0:  # Ignore if requesting resource is 0
                edges.append((f"P{p.PID}", f"R{p.requestingResource}"))

        # Add edges from resources to the process that holds them
        for i, holder in enumerate(self.resources):
            if holder is not None:  # Only add if the resource is held
                edges.append((f"R{i}", f"P{holder}"))

        # Build a readable graph representation
        graph_map = {}
        for src, dest in edges:
            if src not in graph_map:
                graph_map[src] = []
            graph_map[src].append(dest)

        # Generate the graph string
        for node, neighbors in graph_map.items():
            graph_str += f"{node} -> " + " -> ".join(neighbors) + "\n"

        print("\nCurrent Graph Representation:")
        print(graph_str.strip())  # Print the graph
        return edges

 # Function to check for a cycle in the graph
    def has_deadlock(self, processes):
        edges = self.makingEdges(processes)
        graph = {}

        # Build the graph as an adjacency list
        for process, resource in edges:
            if process not in graph:
                graph[process] = []
            graph[process].append(resource)

        # Function to detect a cycle in the graph using DFS
        def detect_cycle(node, visited, stack):
            visited.add(node)
            stack.add(node)

            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if detect_cycle(neighbor, visited, stack):
                        return True
                elif neighbor in stack:
                    return True

            stack.remove(node)
            return False

        # Check for cycles in the graph
        visited = set()
        for node in graph:
            if node not in visited:
                if detect_cycle(node, visited, set()):
                    print(f"Deadlock detected at time: {self.current_time}!")
                    return True

        print("No deadlock.")
        return False
    
    def Recovery(self, processes):
        
        victim_priority = -1
        victim_process = None

        # Identify the victim process with the highest priority
        for p in processes:
            if p.priority > victim_priority:
                victim_priority = p.priority
                victim_process = p

        if victim_process:
            victim_process.bursts=victim_process.parsed_temp
            victim_process.current_burst_index=0
            print(f"Terminating victim process {victim_process.PID} to recover from deadlock.")
            
            # Release all resources held by the victim process
            self.release(victim_process)

            # Remove the victim process from the waiting queue, Gantt chart, and process list
            if victim_process in self.waiting_queue:
                self.waiting_queue.remove(victim_process)

            self.Gantt_Chart = [entry for entry in self.Gantt_Chart if entry[1] != victim_process.PID]
            processes.remove(victim_process)

            # Update the graph to reflect the changes
            self.update_graph(processes)
            print(f"Process {victim_process.PID} terminated and graph updated.")

            # Continue executing remaining processes
            
            self.execute_round_robin(processes)
            heapq.heappush(self.ready_queue, (victim_process.priority, victim_process))



    def update_graph(self, processes):
        edges= [] 
        edges = self.makingEdges(processes)  # Regenerate edges for remaining processes
        print("Graph updated to reflect current state.")


    def increaseCurrentTime(self, period):
        self.current_time += period
        # Check waiting queue
        for process in self.waiting_queue[:]:
            if process.waitingQueueArrival + process.waitingIO <= self.current_time:
                heapq.heappush(self.ready_queue, (process.priority, process))
                self.waiting_queue.remove(process)
                process.waitingIO = 0
                process.waitingQueueArrival = 0

if __name__ == "__main__":
   # print("Starting script")  # Test print
    scheduler = Scheduler()
    print("Scheduler initialized")  # Test print

    try:
        scheduler.readfile("processes.txt")
        print("File read successfully")  # Test print
    except Exception as e:
        print(f"Error reading file: {e}")

    try:
        scheduler.Run()
        print("Scheduler ran successfully")  # Test print
    except Exception as e:
        print(f"Error running scheduler: {e}")

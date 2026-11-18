from agent import Agent 

def main():
    agent = Agent()

    while True: 
        query = input(">> ")
        if not query.strip():
            continue
        
        if query == "/bye":
            print("Good Bye!")
            break 

        response = agent.run(query)
        print(response)


if __name__ =="__main__":
    main()
        
        

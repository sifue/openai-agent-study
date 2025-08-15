from agents import Agent, Runner

agent = Agent(name="Assistant", instructions="あなたは、優秀なAIアシスタントです。")

result = Runner.run_sync(agent, "プログラミングにおける再帰についての俳句を書いてください。")
print(result.final_output)

# Code within the code,
# Functions calling themselves,
# Infinite loop's dance.
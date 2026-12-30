from google_services.youtube import YouTubeAgent


agent = YouTubeAgent()

query = input("Search YouTube: ")

videos = agent.search_videos(query)

for index, video in enumerate(videos, 1):

    print(f"\n{index}. {video['title']}")

    print("Channel:", video["channel"])

    print("URL:", video["url"])
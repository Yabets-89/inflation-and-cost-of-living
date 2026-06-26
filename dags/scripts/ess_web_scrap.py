import requests
from bs4 import BeautifulSoup

# 1. Fetch the target webpage
url = "https://ess.gov.et/"
response = requests.get(url)

# 2. Parse the HTML content using Python's built-in parser
soup = BeautifulSoup(response.text, "html.parser")

# 3. Extract data from the webpage
# Get the text inside the first <h1> tag found
page_title = soup.find("h1").text
print(f"Title: {page_title}")

unordered_list = soup.find_all("ul",class_="elementor-icon-list-items")
print(len(unordered_list))
for ul in unordered_list:
    list_items = ul.find_all("a")
    for item in list_items:
        href = item.get("href")
        print(f"Link Text: {item.text} -> URL: {href}")
#print(unordered_list[0].pretty())
#list_items = unordered_list[0].select(".elementor-icon-list-items")
# Find all hyperlinks on the page
#links = soup.find_all("a")
#for link in links:
#    href = link.get("href")
#    print(f"Link Text: {link.text} -> URL: {href}")
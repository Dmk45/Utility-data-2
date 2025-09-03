#!/usr/bin/env python3
from typing import Any
import sys
import os
from dotenv import load_dotenv
from google import genai
import init
import parse
import render
import Url_retrevive
from google.genai import types
from output_enum import ProviderInfo, Url_Enum
import json

# Load environment variables for the API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_AI_API_KEY"))

class MainJob:
    def __init__(self, csv_path, idx):
        # defines the path to the CSV file, playwright instance and the index of the row to process
        self.csv = csv_path
        self.playwright_instance = init.start()
        self.page = self.playwright_instance.page
        self.output = ProviderInfo()
        target = render.get_csv_cell(self.csv, idx)
        self.output.provider_name = target
        target = target + ' start service form'
        self.url = Url_retrevive.search_google(target)
        self.output.link_to_page = self.url
        url_search_task = Url_retrevive.search_google(self.output.provider_name + ' service area')
        if url_search_task:
            self.output.service_territory = url_search_task
        else:
            self.output.service_territory = 'not found'

    def get_hyperlink(self):
        hyperlinks = self.parser.get_hyperlink()
        self.output.additional_scraping_links = hyperlinks
    
    def fill_empty_fields_from_ai(self, output: ProviderInfo, ai_info: ProviderInfo) -> ProviderInfo:
        """
        For each field in `output`, if it's empty ('' or [] or None),
        overwrite it with the value from `ai_info`.
        """
        for field_name, output_val in output.model_dump().items():
            is_empty = output_val == '' or output_val == [] or output_val is None or output_val == 'not found'
            if is_empty:
                setattr(output, field_name, getattr(ai_info, field_name))
        return output

    def Ai_respone(self, text, data=Any, second_run=False) -> ProviderInfo:
        # return object in these feilds
        # Call Google Gemini to produce a concise requirements summary
        if second_run == False:
            system_instructions = "You are an expert data extractor. Fill out the ProviderInfo JSON schema. If any information cannot be found in the provided text, insert the string 'not found' into the corresponding field. " \
            "The informtion we are collecting is for a service provider's start service form. The text provided is the content of the page." \
            "Only fill our forms with info pertaining to commercail or business services, not residential. If you can't find commercial info put not found into the field" \
            "if the feild that you can't get data for is a list leave it empty if you can't find the information, do not put 'not found' in the list" \
            "The requirenmernts feild means the items you need to bring to the service provider's office or online the feilds that need to be filled out on an online form form to start service"\
            "the payment info feild is the info about what the user does to pay eg the mailbox where they send a cash deposit or the email/phone number they call to pay"\
            "make sure every non list feild is filled with an item if its empty put not found"
        
            response = client.models.generate_content(
            model="gemini-2.5-pro",
            config=types.GenerateContentConfig(
                system_instruction=system_instructions,
                response_mime_type='application/json',
                response_schema=ProviderInfo,
            ),
            contents=[text])
            provider: ProviderInfo = response.parsed
        if second_run == True:
            system_instructions = "You are an expert data extractor. Fill out the ProviderInfo JSON schema I provide u with the data from the webpage. you are also provided some already filled schema only efdit the feilds where nothing was found" \
            " If any information cannot be found in the provided text, insert the string 'not found' into the corresponding field. " \
            "The informtion we are collecting is for a service provider's start service form. The text provided is the content of the page." \
            "Only fill our forms with info pertaining to commercail or business services, not residential. If you can't find commercial info put not found into the field" \
            "if the feild that you can't get data for is a list leave it empty if you can't find the information, do not put 'not found' in the list" \
            "The requirenmernts feild means the items you need to bring to the service provider's office or online the feilds that need to be filled out on an online form form to start service"\
            "make sure every non list feild is filled with an item if its empty put not found"\
        
            response = client.models.generate_content(
            model="gemini-2.5-pro",
            config=types.GenerateContentConfig(
                system_instruction=system_instructions,
                response_mime_type='application/json',
                response_schema=ProviderInfo,
            ),
            contents=[f'webpage{text}, {data.model_dump_json()}'])
            provider: ProviderInfo = response.parsed
        return provider
    def recourseiv_check(self, response: ProviderInfo) -> Url_Enum:
        """
        Recursively check the additional scraping links for missing fields.
        If a field is empty, use the AI response to fill it.
        """

        system_instructions = "you are a decion making bot which decides if the additional links you are given are helpful in filling out the feilds in the data structure provided"\
        "if the feild is not usful return nothing, if it is usful return the link to the page"\
        "order the links by how usful they are, most usful first"\
        "ingore links that are not helpful, do not return them" "dont return links to pfds or other files that are not web pages that includes youtube videos"\
        
        response = client.models.generate_content(
        model="gemini-2.5-pro",
        config=types.GenerateContentConfig(
            system_instruction=system_instructions,
            response_mime_type='application/json',
            response_schema=Url_Enum,
        ),
        contents=([response.model_dump_json()])
        )
        provider: Url_Enum = response.parsed
        return provider
    

    def save_to_databse(self, data: ProviderInfo):
        
        from pymongo.mongo_client import MongoClient
        from pymongo.server_api import ServerApi

        uri = "mongodb+srv://tawwimber:Yb9dPOwkpuTYFSwv@cluster0.dl0zol6.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

        # Create a new client and connect to the server
        client = MongoClient(uri, server_api=ServerApi('1'))

        """
        Upsert the given ProviderInfo into MongoDB, keyed by link_to_page.
        Returns the result of the update_one operation.
        """
        db = client["provider_info_db"]
        collection  = db[data.provider_name]
        doc = data.model_dump()   
        result = collection.update_one(
            {"link_to_page": data.link_to_page},
            {"$set": doc},
            upsert=True
        )
        return data


    def execute(self):
        # TODO check to see how many urls are returned and if they are valid, no more than 3 urls
        check_url = None

        for i in range(4):
            print(i)
            self.parser = parse.Parser(self.url, self.playwright_instance)
            parsed = self.parser.parse_page()


        # If it's a PDF, try to advance using check_url if available; otherwise try to compute it (only on i==0)
            if parsed is False:
                print("Skipping PDF file.")
                print(parsed)
                if check_url and i < len(check_url.url):
                    self.url = check_url.url[i]
                    continue
                if i == 0:
                    # attempt to produce check_url even if first page was a PDF
                    check_url = self.recourseiv_check(self.output)
                    if i < len(check_url.url):
                        self.url = check_url.url[i]
                        continue
                # no URL available to advance to -> stop
                print("No URL available to advance to after skipping PDF.")
                break

        # normal (non-PDF) flow
            ai_info = self.Ai_respone(parsed, data=self.output, second_run=(i > 0))

            if i == 0:
                self.get_hyperlink() # side-effecting call you wanted
            self.output = self.fill_empty_fields_from_ai(self.output, ai_info)

            if i == 0:
                check_url = self.recourseiv_check(self.output)

            # safe assignment: only set self.url if there is an entry at index i
            if check_url and i < len(check_url.url):
                self.url = check_url.url[i]
            else:
                print("No more URLs to assign; stopping loop.")
                break
            
        x = self.save_to_databse(self.output)
        return x

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Error: Invalid arguments.")
        print("Usage: python3 main.py <csv_file_path> <row_index>")
        sys.exit(1)

    csv_file = sys.argv[1]

    try:
        row_idx = int(sys.argv[2])
    except ValueError:
        print(f"Error: Row index must be an integer. Got '{sys.argv[2]}'")
        sys.exit(1)

    # Launch the job for the given row in the CSV
    job = MainJob(csv_file, row_idx)
    summary_text = job.execute()
    # Ensure output directory exists and write a clean JSON file for analytics
    out_dir = os.path.join(os.path.dirname(__file__), 'output')
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        pass

    out_path = os.path.join(out_dir, f"output_row_{row_idx}.json")
    try:
        with open(out_path, 'w', encoding='utf-8') as jf:
            json.dump(summary_text.model_dump(), jf, ensure_ascii=False, indent=2)
        print(f"Wrote JSON output to {out_path}")
    except Exception as e:
        print(f"Failed to write JSON output: {e}")

    # Optional: Print or log the output

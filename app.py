import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import serpapi

def compare(prd_name):
    client = serpapi.Client(api_key=st.secrets["SERPAPI_KEY"])
    results = client.search({
       "engine": "google_shopping",
        "q": prd_name,
        "location": "India",
        "gl": "in",
        })
    shopping_results = results["shopping_results"]
    return shopping_results

st.sidebar.title("Enter the name of product")
prd_name = st.sidebar.text_input("Enter name here")
number=st.sidebar.number_input("Enter number of options here ",min_value=1,max_value=20,step=1)
prd_name=prd_name.strip()
prd_name=prd_name.replace(" ","")

#main section
c1,c2=st.columns(2)
c1.image("price compare .jpeg", width=200)
c2.header("Smart Price Comparison Tool")

prd_comp=[]
prd_price=[]

if prd_name is not None and number is not None:
    if st.sidebar.button("Show compare"):
        shopping_results = compare(prd_name)
        low_price  = float(shopping_results[0].get("price")[1:].replace(",", ""))
        low_price_index = 0

        for _ in range(min(number, len(shopping_results))):
            current_price = float(shopping_results[_].get("price")[1:].replace(",", ""))

            prd_comp.append(shopping_results[_].get("source"))
            prd_price.append(float(shopping_results[_].get("price")[1:].replace(",", "")))

            st.title(f"Options {_+1}")
            c1,c2 = st.columns(2)  
            c1.write("Company")
            c2.write(shopping_results[_].get("title"))

            c1.write("Price")
            c2.write(shopping_results[_].get("price"))

            

           

            

            

            c1.write("Store")
            c2.write(shopping_results[_].get("store_name"))

            c1.write("Delivery")
            c2.write(shopping_results[_].get("delivery"))

            

            c1.write("Availability")
            c2.write(shopping_results[_].get("availability"))

            c1.write("Buy")
            c2.write("[Buy Now](%s)" % shopping_results[_].get("product_link"))

            c1.write("Product ID")
            c2.write(shopping_results[_].get("product_id"))

            

            c1.write("Product Type")
            c2.write(shopping_results[_].get("product_type"))

        

            c1.write("Image")
            c2.image(shopping_results[_].get("thumbnail"),width=100)

            st.write("-----------------------------------------------------------------------------")
            st.write("------------------------------------------------------------------------")

            if(current_price < low_price):
                low_price = current_price
                low_price_index = _


        st.sidebar.write("------------------------------------------")
        st.sidebar.title("Cheapest Option")
        st.sidebar.image(shopping_results[low_price_index].get("thumbnail"),width=200)
        st.sidebar.write(f"Cheapest Price : {shopping_results[low_price_index].get('price')}")
        st.sidebar.write(f"[Link]({shopping_results[low_price_index].get('product_link')})")

        

           
        st.title("Lowest Price")
        c1,c2=st.columns(2)
        c1.write("Company")
        c2.write(shopping_results[low_price_index].get("title"))
        
        c1.write("Price")
        c2.write(shopping_results[low_price_index].get("price"))
        
                    
        
                   
        
                    
        
                    
        
        c1.write("Store")
        c2.write(shopping_results[low_price_index].get("store_name"))
        
        c1.write("Delivery")
        c2.write(shopping_results[low_price_index].get("delivery"))
        
                    
        
        c1.write("Availability")
        c2.write(shopping_results[low_price_index].get("availability"))
        
        c1.write("Buy")
        c2.write("[Buy Now](%s)" % shopping_results[low_price_index].get("product_link"))
        
        c1.write("Product ID")
        c2.write(shopping_results[low_price_index].get("product_id"))
        
                    
        
        c1.write("Product Type")
        c2.write(shopping_results[low_price_index].get("product_type"))
        
                
        
        c1.write("Image")
        c2.image(shopping_results[low_price_index].get("thumbnail"),width=100)


        #Dataframe generation for graph

        df=pd.DataFrame({
            "Product":prd_comp,
            "Price":prd_price
        })

        st.title("Price Comparison Graph")
        c1,c2=st.columns(2)

        c1.bar_chart(df,x="Product",y="Price" )

        c2.area_chart(df,x="Product",y="Price")

        st.line_chart(df,x="Product",y="Price")


        fig,ax = plt.subplots(figsize=(10,6))
        ax.pie(df["Price"], labels=df["Product"], autopct='%1.1f%%')
        st.pyplot(fig)





   

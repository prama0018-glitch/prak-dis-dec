import grpc
from concurrent import futures
from sqlmodel import Field, Session, SQLModel, create_engine, select

# Import generated stubs
import service_pb2
import service_pb2_grpc


class Sdm(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    npp: str
    nama: str
    aktif: bool
    gaji: float


engine = create_engine("sqlite:///departemen-sdm.db")


class SdmServiceServicer(service_pb2_grpc.SdmServiceServicer):
    def GetSdm(self, request, context):
        with Session(engine) as session:
            statement = select(Sdm).where(Sdm.id == request.id)
            results = session.exec(statement)
            sdm_result = results.first()
            if sdm_result is None:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("Sdm not found")
                return service_pb2.SdmResponse()

            return service_pb2.SdmResponse(
                id=sdm_result.id,
                npp=sdm_result.npp,
                nama=sdm_result.nama,
                aktif=sdm_result.aktif,
                gaji=sdm_result.gaji,
            )


def serve():
    # Initialize the server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    service_pb2_grpc.add_SdmServiceServicer_to_server(SdmServiceServicer(), server)

    # Listen on port 50051
    server.add_insecure_port('[::]:50051')
    print("Server started. Listening on port 50051...")

    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
